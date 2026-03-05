import logging
import pytest

logger = logging.getLogger(__name__)

# ----- constants -----
HTTP_CREATED = 201
HTTP_OK = 200

TITLE_CREATE = "Candidate Post"
BODY_CREATE = "Hello from automation"
USER_ID = 1

UPDATED_TITLE = "Candidate Post - Updated"

REQUIRED_POST_KEYS = ("id", "title", "body", "userId")


# ----- helper assertions / utilities -----
def assert_status(resp, expected: int, context: str = "") -> None:
    assert resp.status_code == expected, (
        f"{context} Expected status {expected}, got {resp.status_code}. "
        f"Response body={getattr(resp, 'text', None)} json={getattr(resp, 'json', None)}"
    )


def log_unexpected_status(resp, expected: int, context: str = "") -> None:
    if resp.status_code != expected:
        logger.info(
            "%s Unexpected status. expected=%s actual=%s body=%s json=%s",
            context, expected, resp.status_code,
            getattr(resp, "text", None),
            getattr(resp, "json", None),
        )


def assert_post_has_keys(post_json: dict, keys: tuple[str, ...], context: str = "") -> None:
    missing = [k for k in keys if k not in post_json]
    assert not missing, f"{context} Missing keys: {missing}. got={post_json}"


def assert_positive_int(value, context: str = "") -> None:
    assert isinstance(value, int) and value > 0, f"{context} Expected positive int, got={value}"


@pytest.mark.api
def test_posts_crud_flow(jsonplaceholder_client) -> None:
    # 1) Create
    create_payload = {"title": TITLE_CREATE, "body": BODY_CREATE, "userId": USER_ID}
    create_resp = jsonplaceholder_client.create_post(create_payload)

    assert_status(create_resp, HTTP_CREATED, context="[CREATE]")
    assert create_resp.json.get("title") == TITLE_CREATE
    assert create_resp.json.get("body") == BODY_CREATE
    assert create_resp.json.get("userId") == USER_ID

    post_id = create_resp.json.get("id")
    assert_positive_int(post_id, context="[CREATE] id")

    # 2) Read (JSONPlaceholder may not persist => don't fail on non-200, log instead)
    get_resp = jsonplaceholder_client.get_post(post_id)
    if get_resp.status_code != HTTP_OK:
        log_unexpected_status(get_resp, HTTP_OK, context=f"[READ] GET /posts/{post_id} (non-persistent API)")
    else:
        # Validate structure and that id matches the requested resource id
        assert_post_has_keys(get_resp.json, REQUIRED_POST_KEYS, context="[READ]")
        assert get_resp.json["id"] == post_id, f"[READ] Expected id={post_id}, got={get_resp.json.get('id')}"

    # 3) Update (PATCH) - response can be partial (may not include id)
    patch_payload = {"title": UPDATED_TITLE}
    patch_resp = jsonplaceholder_client.patch_post(post_id, patch_payload)

    assert_status(patch_resp, HTTP_OK, context="[PATCH]")
    assert patch_resp.json.get("title") == UPDATED_TITLE, f"[PATCH] Title not updated. json={patch_resp.json}"

    if "id" in patch_resp.json:
        assert patch_resp.json["id"] == post_id, f"[PATCH] Expected id={post_id}, got={patch_resp.json.get('id')}"
    else:
        logger.info("[PATCH] Partial response without id is acceptable here. json=%s", patch_resp.json)

    # Optional best-effort verification via GET (also tolerant to non-persistence)
    verify_resp = jsonplaceholder_client.get_post(post_id)
    if verify_resp.status_code == HTTP_OK:
        assert_post_has_keys(verify_resp.json, REQUIRED_POST_KEYS, context="[VERIFY AFTER PATCH]")
        assert verify_resp.json["id"] == post_id

    # 4) Delete
    delete_resp = jsonplaceholder_client.delete_post(post_id)
    assert_status(delete_resp, HTTP_OK, context="[DELETE]")