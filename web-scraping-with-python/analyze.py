"""Load products.csv with pandas, fix the types, answer three questions, save the result."""
import pandas as pd

df = pd.read_csv("products.csv", parse_dates=["listed_on"])
df["category"] = df["category"].astype("category")
df["in_stock"] = df["stock_qty"] > 0

print(df.dtypes.to_string(), "\n")
print("rows:", len(df), " duplicate SKUs:", df["sku"].duplicated().sum(), " empty cells:", int(df.isna().sum().sum()), "\n")

summary = df.groupby("category", observed=True).agg(
    products=("sku", "count"),
    median_price=("price", "median"),
    in_stock=("in_stock", "sum"),
)
print(summary.to_string(), "\n")

laptops = df[df["category"] == "laptops"]
print(laptops.nlargest(3, "rating")[["sku", "name", "price", "rating"]].to_string(index=False))

df.to_csv("products_clean.csv", index=False)
