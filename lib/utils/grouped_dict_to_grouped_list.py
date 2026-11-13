def grouped_dict_to_grouped_list(dict_in: dict) -> list:
    """
    Indented to reformat grouped dict to a data structure required to create Javascript Maps.
    :param dict_in: Grouped dict.
    :return: List that can be used for Javacript Maps.
    """
    result = []
    for dict_key, dict_value in dict_in.items():
        result.append(dict_key)
        result.append(dict_value)
    return result


__all__ = ["grouped_dict_to_grouped_list"]

if __name__ == '__main__':
    dict_a = {
        'raw': [{'a1': 2, 'a2': 3}, {'a1': 2, 'a2': 3}, {'a1': 2, 'a2': 3}],
        'link': [{'b1': 2, 'b2': 3}, {'b1': 2, 'b2': 3}]
    }
    mapped_ = grouped_dict_to_grouped_list(dict_a)
    print(mapped_)
    #
    import json
    print(json.dumps(mapped_))
