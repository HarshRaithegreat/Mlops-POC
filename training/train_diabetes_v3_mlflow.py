import argparse
import os
import pickle

import mlflow
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--training-data", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    csv_path = os.path.join(args.training_data, "diabetes.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Training data not found: {csv_path}")

    diabetes = pd.read_csv(csv_path)
    y = diabetes.pop("Y")
    X_train, X_test, y_train, y_test = train_test_split(
        diabetes, y, test_size=0.2, random_state=0
    )

    alpha = float(np.random.choice(np.arange(0.0, 1.0, 0.05)))

    # Azure ML points MLflow at your workspace inside a job
    with mlflow.start_run():
        mlflow.log_param("alpha", alpha)

        reg = Ridge(alpha=alpha)
        reg.fit(X_train, y_train)
        predictions = reg.predict(X_test)

        mse = mean_squared_error(y_test, predictions)
        r2 = r2_score(y_test, predictions)
        mlflow.log_metric("mse", mse)
        mlflow.log_metric("r2", r2)
        print(f"alpha={alpha} mse={mse} r2={r2}")

        # Same location as before, so the release is unchanged
        output_folder = os.path.join(args.output_dir, "outputs", "models")
        os.makedirs(output_folder, exist_ok=True)
        model_path = os.path.join(output_folder, "sklearn_diabetes_model.pkl")
        with open(model_path, "wb") as file:
            pickle.dump(reg, file)

        mlflow.log_artifact(model_path, artifact_path="model")


if __name__ == "__main__":
    main()