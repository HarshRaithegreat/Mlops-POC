import glob
import json
import os
import pickle

import numpy as np
import pandas as pd

model = None


def init():
    global model
    pattern = os.path.join(os.environ["AZUREML_MODEL_DIR"], "**", "*.pkl")
    model_path = glob.glob(pattern, recursive=True)[0]
    with open(model_path, "rb") as f:
        model = pickle.load(f)


def run(raw_data):
    rows = np.array(json.loads(raw_data)["data"])
    # Use the column names seen during training
    frame = pd.DataFrame(rows, columns=model.feature_names_in_)
    return model.predict(frame).tolist()
