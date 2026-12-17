from audit_bout_duplicates import audit


def test_duplicate_identity_counts():
    def row(fid, day, a, b):
        return dict(fight_id=fid, event_date=day, f1_name=a, f2_name=b)
    rows = [row('x', '2020-01-01', 'A B', 'C'),
            row(' x ', '2020-01-01', ' c ', 'a  b'),
            row('x', '2020-01-01', 'A B', 'C'),
            row('y', '2021-01-01', 'A B', 'C'),
            row('NULL', '2021-01-01', 'A B', 'C'),
            row(None, '', 'A B', 'C')]
    assert audit(iter(rows)) == {
        'rows': 6, 'missing_fight_ids': 2, 'missing_date_or_names': 1,
        'fight_id': {'repeated_keys': 1, 'excess_rows': 2},
        'date_and_unordered_names': {'repeated_keys': 2, 'excess_rows': 3},
    }


def test_empty_input():
    assert audit([]) == {
        'rows': 0, 'missing_fight_ids': 0, 'missing_date_or_names': 0,
        'fight_id': {'repeated_keys': 0, 'excess_rows': 0},
        'date_and_unordered_names': {'repeated_keys': 0, 'excess_rows': 0},
    }
