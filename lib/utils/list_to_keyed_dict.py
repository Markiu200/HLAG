def dict_list_to_grouped_dict(list_in: list[dict], key: str, keep_key: bool = False) -> dict:
    """
    Groups dicts in list by key. Result is a dict with keys each holding a list of matching dicts.
    :param list_in: List of dicts.
    :param key: Key to group by.
    :param keep_key: If False, key from original dict will be removed in result dict.
    :return: Grouped dicts.
    """
    result = dict()
    for dict_item in list_in:
        if key in dict_item:
            if dict_item[key] not in result:
                result[dict_item[key]] = []
            dict_copy = dict(dict_item)
            if keep_key is False:
                del dict_copy[key]
            result[dict_item[key]].append(dict_copy)
    return result


__all__ = ["dict_list_to_grouped_dict"]

if __name__ == '__main__':
    list_a = [
        {"mod": "raw", "a1": 2, "a2": 3},
        {"mod": "raw", "a1": 2, "a2": 3},
        {"mod": "raw", "a1": 2, "a2": 3},
        {"mod": "link", "b1": 2, "b2": 3},
        {"mod": "link", "b1": 2, "b2": 3}
    ]
    result_ = dict_list_to_grouped_dict(list_a, "mod")
    print(result_)
    result_ = dict_list_to_grouped_dict(list_a, "mod", True)
    print(result_)
    print(list_a)
