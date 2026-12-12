import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

engine = create_engine(os.environ["DATABASE_URL"])

try:
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("Supabase connected successfully!")
        print(result.scalar())

except Exception as e:
    print("Connection failed:", e)