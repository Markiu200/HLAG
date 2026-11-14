if __name__ == '__main__':
    from sys import path as sys_path
    from pathlib import PurePath
    sys_path.append(str(PurePath(__file__).parent.parent.parent))
from lib.utils.dict_list_to_grouped_dict import dict_list_to_grouped_dict
from lib.utils.grouped_dict_to_grouped_list import grouped_dict_to_grouped_list
