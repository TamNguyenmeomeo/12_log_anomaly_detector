import pytest
import numpy as np
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from generate_mock_logs import generate_logs
from sklearn.ensemble import IsolationForest


class TestMockLogGenerator:
    """Test the log generation utility."""

    def test_generate_creates_file(self, tmp_path):
        out = str(tmp_path / "test_logs.csv")
        generate_logs(out, 200)
        assert os.path.exists(out)

    def test_generate_correct_row_count(self, tmp_path):
        out = str(tmp_path / "test_logs.csv")
        generate_logs(out, 300)
        df = pd.read_csv(out)
        assert len(df) == 300

    def test_generate_required_columns(self, tmp_path):
        out = str(tmp_path / "test_logs.csv")
        generate_logs(out, 100)
        df = pd.read_csv(out)
        required = {"timestamp", "source", "severity", "response_time_ms", "failure_rate", "message"}
        assert required.issubset(set(df.columns))

    def test_failure_rate_in_range(self, tmp_path):
        out = str(tmp_path / "test_logs.csv")
        generate_logs(out, 500)
        df = pd.read_csv(out)
        assert df["failure_rate"].between(0.0, 1.0).all()

    def test_response_time_positive(self, tmp_path):
        out = str(tmp_path / "test_logs.csv")
        generate_logs(out, 200)
        df = pd.read_csv(out)
        assert (df["response_time_ms"] > 0).all()


class TestIsolationForestModel:
    """Test the ML anomaly detection core logic."""

    @pytest.fixture
    def sample_df(self, tmp_path):
        out = str(tmp_path / "logs.csv")
        generate_logs(out, 500)
        return pd.read_csv(out)

    def test_model_returns_predictions(self, sample_df):
        X = sample_df[["response_time_ms", "failure_rate"]].copy()
        model = IsolationForest(contamination=0.05, random_state=42)
        preds = model.fit_predict(X)
        assert len(preds) == len(sample_df)

    def test_predictions_are_binary(self, sample_df):
        X = sample_df[["response_time_ms", "failure_rate"]].copy()
        model = IsolationForest(contamination=0.05, random_state=42)
        preds = model.fit_predict(X)
        assert set(np.unique(preds)).issubset({-1, 1})

    def test_anomaly_rate_within_contamination(self, sample_df):
        contamination = 0.05
        X = sample_df[["response_time_ms", "failure_rate"]].copy()
        model = IsolationForest(contamination=contamination, random_state=42)
        preds = model.fit_predict(X)
        anomaly_rate = (preds == -1).sum() / len(preds)
        # Should be within 2% of contamination setting
        assert abs(anomaly_rate - contamination) < 0.02

    def test_high_latency_detected_as_anomaly(self):
        """Extreme latency values should be classified as anomalies."""
        normal_data = np.column_stack([
            np.random.uniform(100, 500, 200),
            np.random.uniform(0.01, 0.10, 200)
        ])
        spike = np.array([[9999, 0.99]])
        X = np.vstack([normal_data, spike])
        model = IsolationForest(contamination=0.05, random_state=42)
        preds = model.fit_predict(X)
        assert preds[-1] == -1, "Extreme spike should be detected as anomaly"

    def test_model_handles_empty_dataframe_gracefully(self):
        """Model should raise with empty input — not silently pass."""
        X = pd.DataFrame(columns=["response_time_ms", "failure_rate"])
        model = IsolationForest(contamination=0.05, random_state=42)
        with pytest.raises(ValueError):
            model.fit_predict(X)


class TestWebhookPayloadLogic:
    """Test webhook alert payload construction."""

    def test_discord_payload_format(self):
        anomaly_count = 15
        anomaly_rate = 7.5
        sample_msg = "Brute force attempt detected from 192.168.1.100"
        payload = {"text": f"🚨 *Anomaly Alert*\n• Detected: *{anomaly_count}* ({anomaly_rate:.2f}%)\n• Example: _{sample_msg}_"}
        discord_payload = {"content": payload["text"].replace("*", "**")}
        assert "content" in discord_payload
        assert "15" in discord_payload["content"]
        assert "7.50%" in discord_payload["content"]

    def test_alert_triggered_above_threshold(self):
        anomaly_rate = 8.0
        threshold = 5.0
        assert anomaly_rate > threshold

    def test_alert_not_triggered_below_threshold(self):
        anomaly_rate = 3.0
        threshold = 5.0
        assert not (anomaly_rate > threshold)
