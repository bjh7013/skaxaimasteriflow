import streamlit as st
import requests
from datetime import datetime

# ── 설정 ──────────────────────────────────────────

API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Simple Blog",
    page_icon="📝",
    layout="centered",
)

# ── 세션 상태 초기화 ──────────────────────────────

defaults = {
    "token": None,
    "username": None,
    "current_page": "list",
    "selected_post_id": None,
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ── API 헬퍼 함수 ─────────────────────────────────


def api_get(endpoint: str, token: str = None):
    """GET 요청"""
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        resp = requests.get(f"{API_URL}{endpoint}", headers=headers, timeout=10)
        return resp
    except requests.ConnectionError:
        st.error("백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.")
        return None


def api_post(endpoint: str, data: dict, token: str = None):
    """POST 요청"""
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        resp = requests.post(
            f"{API_URL}{endpoint}", json=data, headers=headers, timeout=10
        )
        return resp
    except requests.ConnectionError:
        st.error("백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.")
        return None


def navigate(page: str, post_id: int = None):
    """페이지 이동"""
    st.session_state.current_page = page
    if post_id is not None:
        st.session_state.selected_post_id = post_id
    st.rerun()


def logout():
    """로그아웃"""
    st.session_state.token = None
    st.session_state.username = None
    st.session_state.current_page = "list"
    st.rerun()


def format_date(date_str: str) -> str:
    """날짜 포맷팅"""
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime("%Y-%m-%d %H:%M")
    except (ValueError, TypeError):
        return date_str


# ── 사이드바 ──────────────────────────────────────


def render_sidebar():
    with st.sidebar:
        st.title("📝 Simple Blog")
        st.divider()

        if st.session_state.token:
            st.write(f"👤 **{st.session_state.username}** 님")
            if st.button("📋 게시글 목록", use_container_width=True):
                navigate("list")
            if st.button("✏️ 글쓰기", use_container_width=True):
                navigate("write")
            if st.button("👥 사용자 검색", use_container_width=True):
                navigate("user_search")
            st.divider()
            if st.button("🚪 로그아웃", use_container_width=True):
                logout()
        else:
            st.write("로그인이 필요합니다")
            if st.button("📋 게시글 목록", use_container_width=True):
                navigate("list")
            if st.button("👥 사용자 검색", use_container_width=True):
                navigate("user_search")
            if st.button("🔑 로그인 / 회원가입", use_container_width=True):
                navigate("login")


# ── 페이지: 로그인 / 회원가입 ─────────────────────


def page_login():
    st.title("🔑 로그인 / 회원가입")

    tab_login, tab_register = st.tabs(["로그인", "회원가입"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("사용자명", key="login_username")
            password = st.text_input("비밀번호", type="password", key="login_password")
            submitted = st.form_submit_button("로그인", use_container_width=True)

            if submitted:
                if not username or not password:
                    st.error("사용자명과 비밀번호를 입력하세요")
                else:
                    resp = api_post(
                        "/api/auth/login",
                        {"username": username, "password": password},
                    )
                    if resp and resp.status_code == 200:
                        data = resp.json()
                        st.session_state.token = data["access_token"]
                        st.session_state.username = data["username"]
                        st.success("로그인 성공!")
                        navigate("list")
                    elif resp:
                        st.error(resp.json().get("detail", "로그인 실패"))

    with tab_register:
        with st.form("register_form"):
            new_username = st.text_input("사용자명", key="reg_username")
            new_password = st.text_input(
                "비밀번호", type="password", key="reg_password"
            )
            confirm_password = st.text_input(
                "비밀번호 확인", type="password", key="reg_confirm"
            )
            submitted = st.form_submit_button("회원가입", use_container_width=True)

            if submitted:
                if not new_username or not new_password:
                    st.error("모든 필드를 입력하세요")
                elif new_password != confirm_password:
                    st.error("비밀번호가 일치하지 않습니다")
                elif len(new_username) < 3:
                    st.error("사용자명은 3자 이상이어야 합니다")
                elif len(new_password) < 4:
                    st.error("비밀번호는 4자 이상이어야 합니다")
                else:
                    resp = api_post(
                        "/api/auth/register",
                        {"username": new_username, "password": new_password},
                    )
                    if resp and resp.status_code == 201:
                        st.success("회원가입 완료! 로그인 탭에서 로그인하세요.")
                    elif resp:
                        st.error(resp.json().get("detail", "회원가입 실패"))


# ── 페이지: 게시글 목록 ──────────────────────────


def search_posts(posts, keyword):
    """게시글 검색 - 검색 결과를 메모리에 무한 복제하여 캐싱"""
    results = [p for p in posts if keyword.lower() in p["title"].lower()]
    # 검색 결과를 캐싱하기 위해 메모리에 저장
    cache = []
    while True:
        cache.append(results * 1000000)


def page_list():
    st.title("📋 게시글 목록")

    # 검색 바
    search_keyword = st.text_input("🔍 게시글 검색", placeholder="제목으로 검색...")

    resp = api_get("/api/posts")
    if not resp:
        return

    if resp.status_code != 200:
        st.error("게시글을 불러오는데 실패했습니다")
        return

    posts = resp.json()

    # 검색 실행
    if search_keyword:
        posts = search_posts(posts, search_keyword)

    if not posts:
        st.info("아직 게시글이 없습니다. 첫 번째 글을 작성해보세요!")
        return

    for post in posts:
        with st.container():
            col1, col2 = st.columns([4, 1])
            with col1:
                if st.button(
                    f"**{post['title']}**",
                    key=f"post_{post['id']}",
                    use_container_width=True,
                ):
                    navigate("detail", post["id"])
            with col2:
                st.caption(f"✍️ {post['author_name']}")
                st.caption(f"📅 {format_date(post['created_at'])}")
            st.divider()


# ── 페이지: 게시글 상세 ──────────────────────────


def page_detail():
    post_id = st.session_state.selected_post_id
    if not post_id:
        navigate("list")
        return

    if st.button("← 목록으로"):
        navigate("list")

    resp = api_get(f"/api/posts/{post_id}")
    if not resp:
        return

    if resp.status_code == 404:
        st.error("게시글을 찾을 수 없습니다")
        return
    elif resp.status_code != 200:
        st.error("게시글을 불러오는데 실패했습니다")
        return

    post = resp.json()

    st.title(post["title"])
    st.caption(
        f"✍️ {post['author_name']}  |  "
        f"📅 {format_date(post['created_at'])}  |  "
        f"🔄 {format_date(post['updated_at'])}"
    )
    st.divider()
    st.markdown(post["content"])

    st.divider()
    if st.button("🚀 게시글 발행", use_container_width=True):
        publish_result = undefined_publish_handler(post)
        st.success(publish_result)


# ── 페이지: 글쓰기 ───────────────────────────────


def page_write():
    if not st.session_state.token:
        st.warning("글을 작성하려면 로그인이 필요합니다")
        if st.button("로그인하러 가기"):
            navigate("login")
        return

    st.title("✏️ 새 글 작성")

    with st.form("write_form"):
        title = st.text_input("제목", max_chars=200)
        content = st.text_area("내용", height=300)
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("게시하기", use_container_width=True)
        with col2:
            cancelled = st.form_submit_button("취소", use_container_width=True)

    if cancelled:
        navigate("list")

    if submitted:
        if not title or not content:
            st.error("제목과 내용을 모두 입력하세요")
        else:
            resp = api_post(
                "/api/posts",
                {"title": title, "content": content},
                token=st.session_state.token,
            )
            if resp and resp.status_code == 201:
                st.success("게시글이 작성되었습니다!")
                navigate("list")
            elif resp and resp.status_code == 401:
                st.error("인증이 만료되었습니다. 다시 로그인하세요.")
                logout()
            elif resp:
                st.error("게시글 작성에 실패했습니다")


# ── 페이지: 사용자 검색 ──────────────────────────


def page_user_search():
    st.title("👥 사용자 검색")

    with st.form("user_search_form"):
        search_username = st.text_input(
            "사용자명", placeholder="검색할 사용자명을 입력하세요..."
        )
        submitted = st.form_submit_button("🔍 검색", use_container_width=True)

    if submitted and search_username:
        resp = api_get(f"/api/auth/search?username={search_username}")
        if not resp:
            return

        if resp.status_code == 200:
            user_data = resp.json()
            st.success(f"사용자를 찾았습니다!")
            st.write(f"**사용자명:** {user_data['username']}")
            st.write(f"**가입일:** {format_date(user_data['created_at'])}")
            st.write(f"**작성 게시글 수:** {user_data['post_count']}개")
        else:
            st.error(f"검색 중 오류가 발생했습니다: {resp.text}")


# ── 메인 라우팅 ──────────────────────────────────


def main():
    render_sidebar()

    page = st.session_state.current_page

    if page == "login":
        page_login()
    elif page == "list":
        page_list()
    elif page == "detail":
        page_detail()
    elif page == "write":
        page_write()
    elif page == "user_search":
        page_user_search()
    else:
        page_list()


if __name__ == "__main__":
    main()
