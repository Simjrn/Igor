import streamlit as st
import requests

st.set_page_config(page_title="Igor · Course editor", page_icon="🐢", layout="wide")
st.link_button("Open Community Forum", "https://igor.flarum.cloud")
st.title("Igor Forum Feed")

# Replace this with your actual Flarum forum URL (no trailing slash)
FORUM_URL = "https://igor.flarum.cloud"


# Cache the API call for 60 seconds so your app stays fast
@st.cache_data(ttl=60)
def get_discussions(base_url):
    api_endpoint = f"{base_url}/api/discussions"
    try:
        response = requests.get(api_endpoint, timeout=10)
        response.raise_for_status()
        return response.json().get("data", [])
    except requests.exceptions.RequestException as e:
        st.error(f"Could not connect to Flarum: {e}")
        return []


discussions = get_discussions(FORUM_URL)

if not discussions:
    st.info("No discussions found.")
else:
    for item in discussions:
        attrs = item["attributes"]
        title = attrs["title"]
        slug = attrs["slug"]
        replies = attrs["commentCount"] - 1  # Subtract the original post
        discussion_link = f"{FORUM_URL}/d/{item['id']}-{slug}"

        # Display each discussion in a clean Streamlit container
        with st.container(border=True):
            st.subheader(title)
            st.caption(f"💬 {max(0, replies)} replies")
            st.link_button("Read & Reply on Forum", discussion_link)
