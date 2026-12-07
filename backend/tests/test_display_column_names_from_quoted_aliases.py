"""Display names of query result columns derived from the SQL that produced them."""

from veloiq_framework.utils.views_utils import _derive_display_column_names


def test_a_quoted_alias_is_shown_as_the_name_of_its_field():
    """The native NL parser writes ``table.field as "ALIAS"``: the header is the field name."""
    sql = 'SELECT item.item_number as "ITEM_TYPE" , item.item_description as "DESCRIPTION_TYPE" FROM item'
    assert _derive_display_column_names(sql, ['ITEM_TYPE', 'DESCRIPTION_TYPE']) == [
        'item_number', 'item_description']


def test_an_unquoted_alias_is_still_shown_as_the_name_of_its_field():
    sql = 'SELECT item.item_number as item_type FROM item'
    assert _derive_display_column_names(sql, ['item_type']) == ['item_number']


def test_an_aggregate_column_keeps_its_alias():
    sql = 'SELECT SUM(item.quantity) as "quantity(SUM)" FROM item'
    assert _derive_display_column_names(sql, ['quantity(SUM)']) == ['quantity(SUM)']


def test_an_ambiguous_field_aliased_with_its_table_name_is_headed_by_the_table_name():
    """Two columns of the same field name keep unambiguous headers: the main attribute of an entity,
    aliased with its table name, is headed by that table name."""
    sql = ('SELECT levels.min_quantity as "LEVELS" , item.min_quantity as "min_quantity" FROM levels , item')
    assert _derive_display_column_names(sql, ['LEVELS', 'min_quantity']) == ['levels', 'min_quantity']
