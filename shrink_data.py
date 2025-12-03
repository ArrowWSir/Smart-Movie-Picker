import pickle
import pandas as pd

# OPTION 1: If your large file is 'similarity.pkl'
try:
    print("Loading similarity.pkl...")
    similarity = pickle.load(open('similarity.pkl', 'rb'))

    # Compress by converting complex numbers to simple ones (Float64 -> Float16)
    # This usually reduces size by 75%
    print("Compressing...")
    import numpy as np

    similarity_small = similarity.astype(np.float16)

    # Save as a compressed file
    pickle.dump(similarity_small, open('similarity_compressed.pkl', 'wb'))
    print("Success! Created 'similarity_compressed.pkl'.")
    print("You can now delete the old 'similarity.pkl'.")
except Exception as e:
    print(f"Skipping similarity.pkl: {e}")

# OPTION 2: If your large file is a CSV (like 'movies.csv')
try:
    print("Checking for large CSVs...")
    # Pandas can read/write ZIP files directly.
    # If you have a big csv, just zip it manually or use this:
    # df = pd.read_csv('movies.csv')
    # df.to_csv('movies.csv.gz', compression='gzip', index=False)
except Exception as e:
    pass