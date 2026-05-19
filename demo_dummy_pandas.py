"""Demo script that uses the local `pandas` stub for quick verification."""
import pandas as pd


def run_demo():
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    print("df:", df)
    print("df.head(2):", df.head(2))
    print("df['a']:", df["a"])  # Series

    path = "dummy_out.csv"
    df.to_csv(path)
    print(f"Wrote {path}")

    df2 = pd.read_csv(path)
    print("read back:", df2)

    df3 = pd.DataFrame([{"a": 4, "b": "w"}, {"a": 5, "b": "v"}])
    concat_df = pd.concat([df, df3])
    print("concat:", concat_df)


if __name__ == "__main__":
    run_demo()
