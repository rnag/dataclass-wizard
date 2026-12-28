import pytest

from dataclass_wizard.cli import PyCodeGenerator
from dataclass_wizard.v0.wizard_cli import PyCodeGenerator as LegacyGenerator


@pytest.fixture(params=[PyCodeGenerator, LegacyGenerator],
                ids=['current', 'v0'])
def generator(request):
    return request.param


@pytest.mark.parametrize('experimental', [False, True])
def test_reuses_definition_across_objects_and_lists(generator, experimental):
    data = """{
        "element": {"my_str": "one", "my_int": 1},
        "Elements": [{"myStr": "two", "MyInt": 2}],
        "other_field": {"element": {"my_str": "three", "my_int": 3}}
    }"""
    code = generator(file_contents=data, experimental=experimental).py_code

    assert code.count('class Element:') == 1
    assert code.index('class Element:') < code.index('class OtherField:')
    element = 'Element' if experimental else "'Element'"
    elements = 'list[Element]' if experimental else "List['Element']"
    assert code.count(f'    element: {element}') == 2
    assert f'elements: {elements}' in code
    again = generator(file_contents=data, experimental=experimental)
    assert again.py_code == code


def test_empty_classes_are_distinguished_by_name(generator):
    data = '{"item": {}, "items": [{}], "other": {}}'
    code = generator(file_contents=data).py_code

    assert code.count('class Item:') == 1
    assert code.count('class Other:') == 1
    assert code.count('    pass') == 2


def test_same_name_with_different_fields_is_preserved(generator):
    data = """{
        "item": {"value": 1},
        "other": {"item": {"value": "different"}},
        "last": {"item": {"value": 2}}
    }"""
    code = generator(file_contents=data).py_code

    # Skipping the last definition here would change which Item is bound.
    assert code.count('class Item:') == 3
    assert code.count('    value: int') == 2
    assert '    value: str' in code


def test_duplicate_parent_does_not_hide_a_distinct_child(generator):
    data = """{
        "item": {"detail": {"a": 1}},
        "items": [{"detail": {"b": 2}}]
    }"""
    code = generator(file_contents=data).py_code

    assert code.count('class Item:') == 1
    assert code.count('class Detail:') == 2
    assert '    a: int' in code
    assert '    b: int' in code
