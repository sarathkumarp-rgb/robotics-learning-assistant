import streamlit as st
import io

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

st.set_page_config(
    page_title="Robotics Learning Assistant",
    page_icon="🤖"
)

st.title("🤖 Robotics Learning Assistant")
st.write("Welcome to your Robotics Learning Portal!")

st.subheader("Ask your learning assistant")


# Connect Google Drive
@st.cache_resource
def connect_drive():

    credentials_info = dict(st.secrets["gcp_service_account"])

    credentials = service_account.Credentials.from_service_account_info(
        credentials_info,
        scopes=["https://www.googleapis.com/auth/drive.readonly"]
    )

    service = build(
        "drive",
        "v3",
        credentials=credentials,
        cache_discovery=False
    )

    return service


# Get files from Google Drive
def get_drive_files():

    service = connect_drive()

    root_folder = st.secrets["drive_folder_id"]

    all_files = []

    def scan_folder(folder_id):

        results = service.files().list(
            q=f"'{folder_id}' in parents and trashed=false",
            pageSize=100,
            fields="files(id, name, mimeType, description)"
        ).execute()

        for file in results.get("files", []):

            if file["mimeType"] == "application/vnd.google-apps.folder":

                scan_folder(file["id"])

            else:

                all_files.append(file)

    scan_folder(root_folder)

    return all_files


# Download file
def download_file(file_id):

    service = connect_drive()

    request = service.files().get_media(fileId=file_id)

    file_data = io.BytesIO()

    downloader = MediaIoBaseDownload(file_data, request)

    done = False

    while not done:
        status, done = downloader.next_chunk()

    return file_data.getvalue()


# Search matching files
def search_files(question, files):

    keywords = question.lower().split()

    matches = []

    for file in files:

        filename = file["name"].lower()

        description = (file.get("description") or "").lower()

        score = 0

        for word in keywords:

            if len(word) > 2:

                if word in filename:
                    score += 3

                elif word in description:
                    score += 1

        if score > 0:
            matches.append((score, file))

    matches.sort(key=lambda x: x[0], reverse=True)

    return [file for score, file in matches]


# Main application
question = st.chat_input(
    "Example: Give me the ESP32 home automation coding file"
)

if question:

    st.chat_message("user").write(question)

    with st.chat_message("assistant"):

        try:

            with st.spinner("Searching robotics resources..."):

                files = get_drive_files()

                matches = search_files(question, files)

            if matches:

                st.success(f"Found {len(matches)} matching resource(s)!")

                for file in matches:

                    st.write(f"📁 **{file['name']}**")

                    file_data = download_file(file["id"])

                    st.download_button(
                        label=f"⬇️ Download {file['name']}",
                        data=file_data,
                        file_name=file["name"],
                        key=file["id"]
                    )

            else:

                st.info(
                    "I couldn't find a matching file. "
                    "Try another project name or keyword."
                )

        except Exception as e:

            st.error("Unable to access Google Drive.")

            st.caption(str(e))
