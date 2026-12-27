from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from rocket_risk import cloud


def test_cloud():
    entry = cloud.ROOT / "cloud_app.py"
    with patch.object(cloud, "_jar", side_effect=AssertionError("Unexpected download")):
        app = AppTest.from_file(str(entry), default_timeout=30).run()
        assert not app.exception and not app.error and len(app.metric) == 3
        assert len(app.get("plotly_chart")) >= 8
        assert not app.get("file_uploader")
        app.sidebar.number_input[0].set_value(1.).run()
        assert app.metric[0].value == "0.0%"
        app.sidebar.radio[0].set_value("Live simulation").run()
        assert not app.exception and not app.get("file_uploader")
        with patch.object(cloud, "simulate", side_effect=OSError):
            app.sidebar.button[0].click().run()
            assert any("unavailable" in w.value for w in app.warning)
        app.sidebar.radio[0].set_value("Example results").run()
        assert not app.exception and len(app.metric) == 3


if __name__ == "__main__":
    test_cloud()
