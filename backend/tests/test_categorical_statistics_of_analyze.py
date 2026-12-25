"""Value counts of categorical columns in the statistics of the server aggregation."""
from veloiq_framework.analyze import jm_analyze_rows


def _stats(names):
    return jm_analyze_rows([{"name": name} for name in names], fields=[{"key": "name", "type": "string"}],
                           pk_field=None, category_keys=[], series_keys=[], stats_keys=["name"])["stats"]


def test_every_value_is_counted_up_to_the_limit_of_the_response():
    stats = _stats([str(number) for number in range(200)])
    assert len(stats["categorical"]["name"]) == 200 and stats["categorical_others"] == {}


def test_above_it_only_the_most_frequent_are_sent_with_the_total_of_the_others():
    stats = _stats([str(number) for number in range(300)] + ["7", "7"])
    assert stats["categorical"]["name"][0] == ["7", 3]
    assert len(stats["categorical"]["name"]) == 4 and stats["categorical_others"] == {"name": 296}
