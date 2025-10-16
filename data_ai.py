import streamlit as st
import sqlite3
import chardet
import os
from io import BytesIO
from PIL import Image

# Initialize database
conn = sqlite3.connect("civil_servant_data.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    details TEXT,
    image BLOB
)
""")
conn.commit()

# Function to convert image to bytes
def image_to_bytes(img):
    img_bytes = BytesIO()
    img.save(img_bytes, format="PNG")
    return img_bytes.getvalue()

# Function to display image from bytes
def display_image(img_bytes):
    if img_bytes:
        image = Image.open(BytesIO(img_bytes))
        st.image(image, caption="Uploaded Image", use_container_width=True)

# --- Main App ---
def main():
    st.title("📘 Civil Servant Loan & Goods Management AI")
    st.write("Easily manage, search, and view records with image attachments.")

    menu = ["1️⃣ Add Record", "2️⃣ Search Records", "3️⃣ View All", 
            "4️⃣ Upload Data File", "5️⃣ Statistics", "6️⃣ Delete Record"]
    choice = st.sidebar.selectbox("Select an Option", menu)

    # 1️⃣ Add Record
    if choice == "1️⃣ Add Record":
        st.subheader("Add a New Record")
        name = st.text_input("Full Name")
        category = st.text_input("Category (e.g. Laptop Loan, Uniform Loan)")
        details = st.text_area("Details")
        image_file = st.file_uploader("Attach Image (optional)", type=["png", "jpg", "jpeg"])

        if st.button("Save Record"):
            image_bytes = None
            if image_file:
                img = Image.open(image_file)
                image_bytes = image_to_bytes(img)

            cursor.execute("INSERT INTO info (name, category, details, image) VALUES (?, ?, ?, ?)", 
                           (name, category, details, image_bytes))
            conn.commit()
            st.success("✅ Record saved successfully!")

    # 2️⃣ Search Records
    elif choice == "2️⃣ Search Records":
        st.subheader("Search Records")
        search_term = st.text_input("Enter name or keyword:")
        if st.button("Search"):
            cursor.execute("SELECT * FROM info WHERE name LIKE ? OR category LIKE ? OR details LIKE ?", 
                           ('%'+search_term+'%', '%'+search_term+'%', '%'+search_term+'%'))
            results = cursor.fetchall()
            if results:
                for r in results:
                    st.markdown(f"**Name:** {r[1]}  \n**Category:** {r[2]}  \n**Details:** {r[3]}")
                    display_image(r[4])
                    st.write("---")
            else:
                st.warning("No records found.")

    # 3️⃣ View All
    elif choice == "3️⃣ View All":
        st.subheader("All Records")
        cursor.execute("SELECT * FROM info")
        rows = cursor.fetchall()
        for r in rows:
            st.markdown(f"**Name:** {r[1]}  \n**Category:** {r[2]}  \n**Details:** {r[3]}")
            display_image(r[4])
            st.write("---")

    # 4️⃣ Upload Data File
    elif choice == "4️⃣ Upload Data File":
        st.subheader("Upload a .txt Data File")
        uploaded_file = st.file_uploader("Choose a text file", type=["txt"])
        if uploaded_file is not None:
            raw = uploaded_file.read()
            detected = chardet.detect(raw)
            content = raw.decode(detected["encoding"], errors="ignore")
            st.text_area("File Content", content, height=200)
            st.info(f"Detected encoding: {detected['encoding']}")

    # 5️⃣ Statistics
    elif choice == "5️⃣ Statistics":
        st.subheader("Category Statistics")
        cursor.execute("SELECT category, COUNT(*) FROM info GROUP BY category")
        data = cursor.fetchall()
        if data:
            for category, count in data:
                st.write(f"**{category}**: {count} records")
        else:
            st.warning("No data available yet.")

    # 6️⃣ Delete Record
    elif choice == "6️⃣ Delete Record":
        st.subheader("Delete Record by Name")
        del_name = st.text_input("Enter the name of the person to delete:")
        if st.button("Delete"):
            cursor.execute("DELETE FROM info WHERE name=?", (del_name,))
            conn.commit()
            st.success(f"✅ Record for '{del_name}' deleted successfully.")

if __name__ == "__main__":
    main()
