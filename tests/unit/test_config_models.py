import pytest
from pydantic import ValidationError

from daily_dash.config import FuturesPresentationConfig, NewsProfile


def test_news_profile_validates() -> None:
    profile = NewsProfile.model_validate(
        {
            "schema_version": 1,
            "profile_id": "news-top",
            "pipeline": "news",
            "source_set": "news-top",
            "retrieval": {
                "lookback_hours": 24,
                "max_items_per_source": 50,
            },
            "keywords": {
                "include": ["ai"],
                "exclude": ["sports"],
            },
            "ranking": {
                "candidate_limit": 40,
                "top_k": 10,
                "llm_enabled": True,
                "model_alias": "rank-cheap",
                "min_score": 0.5,
                "backfill_min_items": 5,
            },
            "presentation": {
                "title": "Top News",
                "language": "en",
                "max_items": 10,
            },
        }
    )

    assert profile.profile_id == "news-top"
    assert profile.ranking.model_alias == "rank-cheap"
    assert profile.ranking.backfill_min_items == 5


def test_news_profile_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        NewsProfile.model_validate(
            {
                "schema_version": 1,
                "profile_id": "news-top",
                "pipeline": "news",
                "source_set": "news-top",
                "retrieval": {},
                "keywords": {},
                "ranking": {},
                "presentation": {
                    "title": "Top News",
                },
                "unexpected": True,
            }
        )


def test_news_profile_rejects_top_k_above_candidate_limit() -> None:
    with pytest.raises(ValidationError):
        NewsProfile.model_validate(
            {
                "schema_version": 1,
                "profile_id": "news-top",
                "pipeline": "news",
                "source_set": "news-top",
                "retrieval": {},
                "keywords": {},
                "ranking": {
                    "candidate_limit": 10,
                    "top_k": 20,
                },
                "presentation": {
                    "title": "Top News",
                    "max_items": 10,
                },
            }
        )


def test_news_profile_rejects_backfill_above_top_k() -> None:
    with pytest.raises(ValidationError, match="backfill_min_items"):
        NewsProfile.model_validate(
            {
                "schema_version": 1,
                "profile_id": "news-top",
                "pipeline": "news",
                "source_set": "news-top",
                "retrieval": {},
                "keywords": {},
                "ranking": {
                    "candidate_limit": 20,
                    "top_k": 10,
                    "backfill_min_items": 11,
                },
                "presentation": {
                    "title": "Top News",
                    "max_items": 10,
                },
            }
        )


def test_x_watchlist_profile_and_source_set_load() -> None:
    from pathlib import Path

    from daily_dash.config.loader import load_x_watchlist_profile, load_x_watchlist_source_set

    root = Path(__file__).resolve().parents[2]
    profile = load_x_watchlist_profile(root / "config/profiles/x-watchlist.yaml")
    source = load_x_watchlist_source_set(root / "config/sources/x-watchlist.yaml")
    assert profile.retrieval.model_alias == "x-retrieve"
    assert profile.ranking.model_alias == "rank-cheap"
    assert source.handles == [
        "KobeissiLetter",
        "AndreasSteno",
        "markoinny",
        "NickTimiraos",
        "DeItaone",
        "elerianm",
    ]


def test_futures_presentation_threshold_defaults_validates_and_loads() -> None:
    from pathlib import Path

    from daily_dash.config.loader import load_futures_profile

    assert FuturesPresentationConfig().change_highlight_threshold_pct == 1.0
    with pytest.raises(ValidationError):
        FuturesPresentationConfig(change_highlight_threshold_pct=-0.1)

    root = Path(__file__).resolve().parents[2]
    profile = load_futures_profile(root / "config/profiles/futures.yaml")
    assert profile.presentation.change_highlight_threshold_pct == 1.0


def test_wsb_source_configuration_has_no_rss_fallback() -> None:
    from pathlib import Path

    from daily_dash.config.loader import load_wsb_source_set
    from daily_dash.config.models import WsbSourceSet

    root = Path(__file__).resolve().parents[2]
    source = load_wsb_source_set(root / "config/sources/wsb.yaml")
    assert source.listings == ["new", "hot", "rising", "top_day", "top_week"]
    assert "rss_url" not in source.model_dump()
    with pytest.raises(ValidationError, match="rss_url"):
        WsbSourceSet.model_validate(
            {**source.model_dump(), "rss_url": "https://example.test/wsb.rss"}
        )
