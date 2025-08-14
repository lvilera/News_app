import streamlit as st
import pandas as pd
from newspaper import Article
from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive

st.title("📰 News Parser & Google Drive Uploader")

# Input URLs
urls_input = st.text_area("Paste article URLs (one per line):")
urls = [url.strip() for url in urls_input.split('\n') if url.strip()]

if st.button("Parse & Upload"):
    if not urls:
        st.warning("Please enter at least one URL.")
    else:
        articles = []
        for url in urls:
            try:
                article = Article(url)
                article.download()
                article.parse()
                article.nlp()
                articles.append({
                    'Title': article.title,
                    'Author': ', '.join(article.authors),
                    'Published Date': article.publish_date,
                    'Source URL': url,
                    'Summary': article.summary,
                    'Full Text': article.text
                })
                st.success(f"Parsed: {article.title}")
            except Exception as e:
                st.error(f"Failed to process {url}: {e}")

        # Save to Excel
        df = pd.DataFrame(articles)
        excel_file = 'News_Articles.xlsx'
        df.to_excel(excel_file, index=False)

        # Upload to Google Drive
        try:
            gauth = GoogleAuth()
            gauth.LocalWebserverAuth()
            drive = GoogleDrive(gauth)
            file = drive.CreateFile({'title': excel_file})
            file.SetContentFile(excel_file)
            file.Upload()
            st.success("✅ Excel file uploaded to Google Drive.")
        except Exception as e:
            st.error(f"Google Drive upload failed: {e}")

        st.download_button("Download Excel File", data=open(excel_file, "rb"), file_name=excel_file)

