import os
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
from dotenv import load_dotenv
from groq import Groq

# ==============================
# 🔐 LOAD ENV VARIABLES
# ==============================
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("❌ GROQ_API_KEY not found in .env")

client = Groq(api_key=api_key)

# ==============================
# 📂 LOAD CSV
# ==============================
df = pd.read_csv("heart.csv")

# ==============================
# 🛢️ SQLITE DATABASE
# ==============================
conn = sqlite3.connect("heart.db")
df.to_sql("heart", conn, if_exists="replace", index=False)

# ==============================
# 🧠 CLEAN SQL FUNCTION
# ==============================
def clean_sql(sql):
    return sql.replace("```sql", "").replace("```", "").strip()

# ==============================
# 🤖 GENERATE SQL USING GROQ
# ==============================
def generate_sql(question):
    prompt = f"""
You are an expert SQL analyst.

Table name: heart

Columns:
{', '.join(df.columns)}

Convert the following question into a valid SQLite SQL query.

Rules:
- Only return SQL query
- No explanation
- Use correct column names exactly as given
- Use LIMIT 10 if needed

Question:
{question}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.0,
        max_tokens=300,
        messages=[
            {"role": "system", "content": "You generate only SQL queries."},
            {"role": "user", "content": prompt}
        ]
    )

    sql = response.choices[0].message.content
    return clean_sql(sql)

# ==============================
# 📊 PLOT FUNCTION (MATPLOTLIB)
# ==============================
def plot_data(result_df):
    try:
        if result_df.shape[1] >= 2:
            x = result_df.iloc[:, 0]
            y = result_df.iloc[:, 1]

            plt.figure()
            plt.bar(x.astype(str), y)
            plt.xlabel(result_df.columns[0])
            plt.ylabel(result_df.columns[1])
            plt.title("Query Visualization")
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.show()
        else:
            print("⚠️ Not enough columns to plot.")
    except Exception as e:
        print("❌ Plot Error:", e)

# ==============================
# 🚀 MAIN LOOP
# ==============================
print("\n🚀 AI SQL Data Analyst (SQLite + Groq)")
print("Type 'exit' to quit\n")

while True:
    question = input("💬 Ask your question: ")

    if question.lower() == "exit":
        print("👋 Exiting...")
        break

    try:
        # 🧠 Generate SQL
        sql_query = generate_sql(question)

        print("\n🧾 Generated SQL:")
        print(sql_query)

        # 🔍 Execute SQL
        result_df = pd.read_sql_query(sql_query, conn)

        print("\n📊 Result:")
        print(result_df.head())

        # 📈 Plot chart
        plot_data(result_df)

    except Exception as e:
        print("❌ Error:", e)