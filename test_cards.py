from build import make_cards, verify

def test_rules():
    verify(make_cards())

def test_no_free_turns():
    for column in zip(*make_cards()):
        assert {go for delay,go in column} == {0,1}

def test_reproduce():
    assert make_cards()==make_cards()
