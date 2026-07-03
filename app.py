import streamlit as st
import sqlite3
import requests

# ---------------- Page Config ----------------
st.set_page_config(
    page_title="Quote Generator",
    page_icon="💬",
    layout="centered"
)

# ---------------- CSS ----------------
st.markdown("""
<style>
.stApp{
    background: linear-gradient(135deg,#1e3a8a,#2563eb,#60a5fa);
}

/* Main Title */
h1{
    color:white !important;
    text-align:center;
    font-size:48px !important;
    font-weight:bold;
}

/* Normal Text */
p{
    color:white !important;
    font-size:18px;
    text-align:center;
}

/* Quote Card */
.quote-card{
    background:white;
    padding:30px;
    border-radius:18px;
    box-shadow:0px 8px 20px rgba(0,0,0,0.25);
    margin-top:20px;
}

.quote-card h3{
    color:#111827;
    font-size:30px;
    text-align:center;
}

.quote-card h4{
    color:#2563eb;
    text-align:right;
    margin-top:20px;
}

/* History Title */
h3{
    color:white !important;
}

/* History Card */
.history-card{
    background:white;
    color:#111827;
    padding:18px;
    border-radius:12px;
    margin-bottom:12px;
    border-left:6px solid #2563eb;
    box-shadow:0px 4px 10px rgba(0,0,0,0.15);
}

.history-card b{
    color:#111827;
}

.history-card i{
    color:#2563eb;
}
</style>
""", unsafe_allow_html=True)

# ---------------- Database ----------------
conn = sqlite3.connect("quotes.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quote TEXT,
    author TEXT
)
""")

conn.commit()

# ---------------- Title ----------------
st.title("💬 Quote Generator with History")
st.write("Click the button below to get a random motivational quote.")

# ---------------- Generate Quote ----------------
if st.button("✨ Generate Quote"):

    try:
        response = requests.get(
            "https://zenquotes.io/api/random",
            timeout=5
        )

        if response.status_code == 200:

            data = response.json()[0]

            quote = data["q"]
            author = data["a"]

            c.execute(
                "INSERT INTO history(quote,author) VALUES(?,?)",
                (quote, author)
            )

            conn.commit()

            st.markdown(f"""
            <div class="quote-card">
                <h3>"{quote}"</h3>
                <h4>— {author}</h4>
            </div>
            """, unsafe_allow_html=True)

        else:
            st.error("Unable to fetch quote.")

    except requests.exceptions.RequestException:
        st.error("No internet connection or Quote API is unavailable.")

st.divider()

# ---------------- Quote History ----------------
st.subheader("📜 Quote History")

c.execute("""
SELECT quote,author
FROM history
ORDER BY id DESC
""")

rows = c.fetchall()

if rows:

    for quote, author in rows:

        st.markdown(f"""
        <div class="history-card">
            <b>{quote}</b><br><br>
            <i>— {author}</i>
        </div>
        """, unsafe_allow_html=True)

else:
    st.info("No quotes generated yet.")

conn.close()