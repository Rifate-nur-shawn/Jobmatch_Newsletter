import sqlalchemy
from sqlalchemy import create_engine, inspect, text


# Connection string from app/db/database.py
# SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost:5433/jobmatch"
SQLALCHEMY_DATABASE_URL = "sqlite:///./jobmatch.db"

def inspect_db():
    try:
        engine = create_engine(SQLALCHEMY_DATABASE_URL)
        inspector = inspect(engine)
        
        table_names = inspector.get_table_names()
        
        if not table_names:
            print("No tables found in the database.")
            return

        print(f"Found tables: {table_names}\n")
        
        with engine.connect() as connection:
            for table in table_names:
                print(f"=== Table: {table} ===")
                
                # Columns
                columns = inspector.get_columns(table)
                print("Columns:")
                for col in columns:
                    print(f"  - {col['name']} ({col['type']})")
                
                # Rows
                print("\nRows:")
                query = text(f"SELECT * FROM {table}")
                result = connection.execute(query)
                rows = result.fetchall()
                
                if not rows:
                    print("  (No rows)")
                else:
                    # Simple print without pandas
                    keys = result.keys()
                    print(f"  Columns: {list(keys)}")
                    for row in rows:
                        print(f"  {row}")
                
                print("\n" + "-"*30 + "\n")

    except Exception as e:
        print(f"Error connecting to database: {e}")

if __name__ == "__main__":
    inspect_db()
