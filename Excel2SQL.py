import duckdb
import pandas as pd
import pyodbc
import time
from sqlalchemy import create_engine
start = time.time()

rel = duckdb.sql("""
    SELECT Suppliers.SupplierName,StockItemName,sum(Quantity-PickedQuantity) MissingQuantity
         FROM read_xlsx('orders.xlsx', sheet='OrderLines') OrderLines
         INNER JOIN read_xlsx('orders.xlsx', sheet='StockItems') StockItems
             ON OrderLines.StockItemId=StockItems.StockItemId
         INNER JOIN read_xlsx('orders.xlsx', sheet='Suppliers') Suppliers
             ON StockItems.SupplierID=Suppliers.SupplierID
    WHERE Quantity <> PickedQuantity
    GROUP BY Suppliers.SupplierName,StockItemName
    ORDER BY SupplierName,StockItemName;
""")

df = rel.df()
n = len(df)
print(f"{n} missing Items")
if n != 0:
    engine = create_engine("mssql+pyodbc://johndoe:johndoepassword@127.0.0.1/WideWorldImporters?driver=ODBC+Driver+17+for+SQL+Server")
    df.to_sql("MissingItems", engine, if_exists="append", index=False)
    print("MissingItems database updated")

end = time.time()
elapsed = end - start

print(f"Task completed in {elapsed:.3f} seconds.")
    