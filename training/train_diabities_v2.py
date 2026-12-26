
import argparse
import os
import pickle

import numpy as np
import pandas as pd

from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--training-data", required=True)
    parser.add_argument("--output-dir", required=True)

    args = parser.parse_args()

    # Locate the uploaded diabetes CSV
    data_folder = args.training_data

    csv_path = os.path.join(data_folder, "diabetes.csv")

    if not os.path.exists(csv_path):
        raise FileNotFoundError(
            f"Training data not found: {csv_path}"
        )

    print("Loading training data...")
    diabetes = pd.read_csv(csv_path)

    print("Dataset dimensions:", diabetes.shape)

    y = diabetes.pop("Y")

    X_train, X_test, y_train, y_test = train_test_split(
        diabetes,
        y,
        test_size=0.2,
        random_state=0
    )

    print("Training Ridge regression model...")

    alphas = np.arange(0.0, 1.0, 0.05)
    alpha = float(
        np.random.choice(alphas)
    )

    print("Alpha:", alpha)

    reg = Ridge(alpha=alpha)
    reg.fit(X_train, y_train)

    print("Coefficients:", reg.coef_)

    predictions = reg.predict(X_test)

    mse = mean_squared_error(
        y_test,
        predictions
    )

    print("Mean Squared Error:", mse)

    # Save model to Azure ML job output
    output_folder = os.path.join(
        args.output_dir,
        "outputs",
        "models"
    )

    os.makedirs(output_folder, exist_ok=True)

    model_path = os.path.join(
        output_folder,
        "sklearn_diabetes_model.pkl"
    )

    with open(model_path, "wb") as file:
        pickle.dump(reg, file)

    print("Model saved:", model_path)


if __name__ == "__main__":
    main()
