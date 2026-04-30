import pandas as pd
from sqlalchemy import create_engine
from urllib.parse import quote_plus
import dotenv
import os

# Load environment variables
dotenv.load_dotenv("../backend/.env")

# -------------------------------
# DATABASE CONNECTION
# -------------------------------

DATABASE_URL = os.getenv("DATABASE_URL")

# Parse and encode password if needed
from urllib.parse import urlparse, urlunparse
parsed = urlparse(DATABASE_URL)
if '@' in parsed.netloc:
    user_pass, host_port = parsed.netloc.rsplit('@', 1)
    user, password = user_pass.split(':', 1)
    encoded_password = quote_plus(password)
    new_netloc = f"{user}:{encoded_password}@{host_port}"
    DATABASE_URL = urlunparse(parsed._replace(netloc=new_netloc))

engine = create_engine(DATABASE_URL)

# -------------------------------
# READ EXCEL FILE
# -------------------------------

file_path = "../dataset/Rdir_2011_02_HIMACHAL_PRADESH.xls"

print("Reading Excel file...")

df = pd.read_excel(file_path)

print("Dataset Loaded Successfully")
print(f"Total Rows Found: {len(df)}")

# -------------------------------
# CLEAN COLUMN NAMES
# -------------------------------

df.columns = df.columns.str.strip()

# -------------------------------
# COUNTRY TABLE
# -------------------------------

country_df = pd.DataFrame([
    {
        "name": "India",
        "code": "IN"
    }
])

print("Inserting Country...")
country_df.to_sql(
    "Country",
    engine,
    if_exists="append",
    index=False
)

# -------------------------------
# STATE TABLE
# -------------------------------

state_df = df[["MDDS STC", "STATE NAME"]].drop_duplicates()

state_df.columns = ["code", "name"]

state_df["countryId"] = 1

print("Inserting States...")
state_df.to_sql(
    "State",
    engine,
    if_exists="append",
    index=False
)

print("States Imported Successfully")

print("STEP 1 IMPORT COMPLETE")
print("Next we will import District → SubDistrict → Village")