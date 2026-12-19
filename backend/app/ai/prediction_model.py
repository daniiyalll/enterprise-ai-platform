import os

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "trained_model.pkl")
DATASET_PATH = os.path.normpath(
    os.path.join(BASE_DIR, "..", "..", "dataset", "risk_training_data.csv")
)


class WorkflowRiskModel:
    """Risk model with lazy loading.

    The bundled pickle was trained with scikit-learn 1.8; on runtimes with
    an older scikit-learn it may fail to load/predict. In that case the
    model retrains in memory from the small bundled CSV instead of
    crashing the app.
    """

    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model_path = MODEL_PATH
        self._loaded = False

    def train(self, file_path=DATASET_PATH, save=True):
        data = np.genfromtxt(file_path, delimiter=",", skip_header=1)
        X, y = data[:, :-1], data[:, -1].astype(int)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        self.model.fit(X_train, y_train)
        accuracy = accuracy_score(y_test, self.model.predict(X_test))
        if save:
            try:
                joblib.dump(self.model, self.model_path)
            except OSError:
                pass  # read-only filesystem (serverless) - keep in memory
        self._loaded = True
        return accuracy

    def load(self):
        self.model = joblib.load(self.model_path)
        self._loaded = True

    def is_trained(self):
        return os.path.exists(self.model_path)

    def ensure_loaded(self):
        if self._loaded:
            return
        try:
            if self.is_trained():
                self.load()
                n = int(getattr(self.model, "n_features_in_", 3))
                self.model.predict([[1.0] * n])  # smoke-test version compat
                return
        except Exception:
            pass
        self.train(save=False)

    def predict(self, features):
        self.ensure_loaded()
        prediction = self.model.predict([features])
        probability = self.model.predict_proba([features])
        return {"risk": int(prediction[0]),
                "confidence": float(max(probability[0]))}


workflow_model = WorkflowRiskModel()
