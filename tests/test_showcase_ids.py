# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later

import pytest

from zeroad.scenario_ids import EntityIds, HEADER


def test_insertion_and_reordering_preserve_existing_showcase_ids(tmp_path):
    file = tmp_path / "ids.tsv"
    file.write_text(f"{HEADER}\n11\tstructures/dac/house\t1\t2\t3\n12\tgaia/tree/fir\t0\t3\t4\n")
    ids = EntityIds(file)
    house = ("structures/dac/house", 1, 2.0, 3.0, 4.5)
    tree = ("gaia/tree/fir", 0, 3.0, 4.0, 1.0)
    rite = ("structures/dac/rite_harvest", 1, 1.0, 1.0, 0.0)
    assert ids.assign([rite, tree, house]) == [13, 12, 11]
    ids.save()
    assert EntityIds(file).assign([tree, house, rite]) == [12, 11, 13]
    assert EntityIds(file).assign([("units/dac/messenger", 1, 6.0, 5.0, 0.0)]) == [14]


def test_duplicate_positions_are_reported_before_allocating_ids(tmp_path):
    file = tmp_path / "ids.tsv"
    file.write_text(HEADER + "\n")
    ids = EntityIds(file)
    house = ("structures/dac/house", 1, 2.0, 3.0, 0.0)
    with pytest.raises(ValueError, match="same point"):
        ids.assign([house, house])
    assert not ids.ids
