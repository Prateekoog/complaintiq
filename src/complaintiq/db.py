"""Read analysis views from PostgreSQL."""
import os

import pandas as pd
from sqlalchemy import create_engine

URL = os.environ.get("DATABASE_URL", "postgresql+psycopg2:///complaintiq")


def read(view, dates=()):
    with create_engine(URL).connect() as con:
        return pd.read_sql_query(f"SELECT * FROM {view}", con, parse_dates=list(dates))
