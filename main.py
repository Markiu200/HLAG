from pathlib import PurePath
from os import path as os_path
import logging
import re
import json
# Own imports
from init_config import init_config, init_logger
from lib.n_config import Config
from lib.module_manager import ModuleManager
from lib.toolbox import Toolbox
from lib.document_node import DocumentNode
from lib.structure_scanner import StructureScanner
from lib.assets_manager import AssetsManager
from lib.code_block import CodeBlock
from lib.content_manager import ContentManager
from assets.html_snippets import html_snippets
from utils import dict_list_to_grouped_dict, grouped_dict_to_grouped_list
# from lib.linker import Linker


# todo output directory created if doesn't exist
# todo documentation on usage of modules
# todo add config for "Home" in outline
# todo css_manager instantiated early to be able to choose styles
# todo db_manager gets all dictionaries from structure_scanner
#
# todo gui registration for pm modules
# todo make Tagmatcher as some sort of utility

def main(config: Config, module_manager: ModuleManager):
    config_ns = config.get_base_config()
    toolbox = module_manager.toolbox
    assets_dir = PurePath(PurePath(__file__).parent, "assets")

    #
    # Pre-checks
    #
    ## Check if output directory in config:output_path exists (required in printing step)
    if not os_path.isdir(str(config_ns.get("output_path"))):
        raise NotADirectoryError(f"Output directory {str(config_ns.get('output_path'))} doesn't exist.")

    #
    # Set up logger
    #
    logger = None
    if config_ns.get("logger_name"):
        logger = logging.getLogger(config.get_base_config().get("logger_name"))

    #
    # Set up root node
    #
    try:
        if not os_path.isdir(str(config_ns.get("target_path"))):
            raise NotADirectoryError()
        DocumentNode.set_root_path(config_ns.get("target_path"))
        root_node = DocumentNode(config_ns.get("target_path"), True)
        root_node.set_metadata("title", "Home")
        # root_node.set_metadata("relPath", "_")
        # root_node.set_metadata("hostPath", "_")
        # root_node.set_metadata("relLink", "_")
        #
    except NotADirectoryError as e:
        if logger:
            logger.critical(f"Source path {config_ns.get('target_path')} is not an directory")
        raise e

    #
    # Structure scanner part
    #
    try:
        if root_node:
            structure_scanner = StructureScanner(root_node)
            ## Register checks
            checks_list = module_manager.get_checks_list()
            checks_list.sort(key=lambda chck: chck.check_priority)
            for check in checks_list:
                structure_scanner.register_check(check.check, check.check_type)
            structure_scanner.scan()
            toolbox.structure_scanner = structure_scanner
    except NotADirectoryError as e:
        if logger:
            logger.critical(f"Source path {config_ns.get('target_path')} is not an directory")
        raise e

    #
    # Assets manager part
    #
    try:
        if not os_path.isdir(config_ns.get('output_path')):
            raise NotADirectoryError(f"Output path {config_ns.get('output_path')} is not an directory")
        pattern = re.compile('[^a-zA-Z0-9 ]')
        if pattern.search(config_ns.get('assets_dir_name')):
            raise ValueError(f"Assets directory name contains illegal characters, it should contain only alphanumeric characters.")
        assets_manager = AssetsManager(
            assets_dir_name=config_ns.get('assets_dir_name'),
            input_dir_path=config_ns.get('target_path'),
            output_dir_path=config_ns.get('output_path')
        )
        toolbox.assets_manager = assets_manager
    except Exception as e:
        if logger:
            logger.critical(e)
        raise e

    #
    # Javascript manager part
    #
    js_manager = CodeBlock("<script>", "</script>")
    toolbox.js_manager = js_manager
    ## Register static JS
    js_manager.register(PurePath(assets_dir, "js", "state_manager.js"), is_file=True, is_delayed=False)
    js_manager.register(PurePath(assets_dir, "js", "state_manager.js"), is_file=True, is_delayed=True)

    #
    # CSS manager part
    #
    css_manager = CodeBlock("<style>", "</style>", logger_name=config_ns.get("logger_name"))
    toolbox.css_manager = css_manager
    ## Register default CSS
    css_manager.register(PurePath(assets_dir, "css", "default.css"), is_file=True, is_delayed=False)

    #
    # ContentManager part
    #
    content_manager = ContentManager(module_manager.get_modules_dict_by_codename())
    toolbox.content_manager = content_manager
    content_manager.run(root_node)
    # todo move to proper thing
    # content_records = json.dumps(content_manager.get_records())
    # js_manager.register(content_records, is_file=False, is_delayed=True)

    #
    # JS population - static module superclass
    #
    js_manager.register(PurePath(assets_dir, "js", "js_module_instance.js"), is_file=True, is_delayed=False)

    # todo
    # JS population - Linker
    # todo

    #
    # JS population - RefResolver
    #
    js_manager.register(PurePath(assets_dir, "js", "js_ref_resolver.js"), is_file=True, is_delayed=False)

    #
    # JS population - ContentManager / CodeBocks - register prints for used PMModules
    #
    encountered_modules_codenames = [x.codename for x in content_manager.get_used_modules()]
    registered_prints = module_manager.get_prints_list()
    for codename in encountered_modules_codenames:
        module_prints = [x for x in registered_prints if x.codename == codename]
        for a_print in module_prints:
            if a_print.print_type == "js":
                js_manager.register(a_print.value, is_file=a_print.is_file, is_delayed=a_print.is_delayed)
            elif a_print.print_type == "css":
                css_manager.register(a_print.value, is_file=a_print.is_file, is_delayed=a_print.is_delayed)

    # todo
    # JS population - ContentManager JS itself
    # todo
    try:
        with open(PurePath(assets_dir, "js", "js_content_manager.js")) as f:
            cm_print = f.read()
            #
            ## Instances
            cm_records = content_manager.get_records()
            cm_grouped_records = dict_list_to_grouped_dict(cm_records, "module")
            cm_grouped_records_list = grouped_dict_to_grouped_list(cm_grouped_records)
            cm_map = "".join(["static instanceDB = new Map(", json.dumps(cm_grouped_records_list), ");"])
            #
            ## Controllers
            cm_used_modules = content_manager.get_used_modules()
            all_pm_modules = module_manager.get_modules_dict_by_codename()
            cm_controllers_map = "["
            for used_module in cm_used_modules:
                pm_controller = all_pm_modules.get(used_module.codename).module_info.get("controller")
                if pm_controller is None:
                    pm_controller = "null"
                cm_controllers_map = "".join([cm_controllers_map, f'["{used_module.codename}", {pm_controller}],'])
            cm_controllers_map = "".join([cm_controllers_map, ']'])
            #
            # static controllerMap = new Map([
            #     ["py_doc_navigation", null],
            #     ["code_copy", CodeCopyModuleController],
            #     ["raw", RawModuleController]
            # ]);
            cm_controllers = "".join(["static controllerMap = new Map(", cm_controllers_map, ");"])
            #
            ## Print
            cm_print = cm_print.replace("//PLACEHOLDER_FOR_INSTANCEDB", cm_map)
            cm_print = cm_print.replace("//PLACEHOLDER_FOR_CONTROLLERMAP", cm_controllers)
            js_manager.register(cm_print, is_file=False, is_delayed=False)
    except FileNotFoundError as e:
        if logger:
            logger.error(f'ContentManager print file not found in {PurePath(assets_dir, "js", "js_content_manager.js")}!')

    #
    # Other parts here
    #

    #
    # Printing part
    #
    # Steps:
    # 1. Output directory must already exist - check that maybe before all the algoriths above.
    #    a. Assets directory may not exist, it may not be needed - AssetsManager will create one if needed
    # 2. Open file in config:output_path with name of config:output_name.
    # 3. Write in all the static code and code received from all other classes.
    #    a. By this time, all CodeBlocks should have all the code registered in them.
    # 4. Done.
    #
    file_name = str(PurePath(config_ns.get("output_path"), config_ns.get("output_name")))
    with open(file_name, "wt") as f:
        beginning_code = html_snippets.get("beginning")
        beginning_code = beginning_code.replace("!PLACEHOLDER:TITLE!", config_ns.get("output_title"))
        f.write(beginning_code)
        f.write(css_manager.print())
        f.write(html_snippets.get("middle"))
        f.write(html_snippets.get("nav"))
        f.write(html_snippets.get("main"))
        f.write(js_manager.print())
        f.write(html_snippets.get("ending"))

    return 0

    # Printer is instantiated
    printer = Printer()
    printer.set_output_file_path(PurePath(
        config.get_base_config().get("output_path"),
        config.get_base_config().get("output_name"))
    )

    #
    #   REGISTERING EVERYTHING FOR PRINTING
    #   register them in appropriate order
    #

    this_file_dir = PurePath(__file__).parent

    # Register JS parts for printing
    # Linker
    JSManager.register_print(Linker.print_js())
    # ReferenceResolver
    JSManager.register_file(PurePath(this_file_dir, r"snippets\ref_resolver.js"))
    # Modules dependencies
    JSManager.register_file(PurePath(this_file_dir, r"assets/js/js_module_instance.js"))
    # ContentManager
    JSManager.register_print(ContentManager.print_js())
    # All of that to the printer
    printer.register(JSManager.print())

    # Print
    # printer.print()
    print("Done")


if __name__ == "__main__":
    # Configure logger
    init_logger()

    # Start Config
    config_ = init_config(PurePath(__file__).parent)

    # Initialize Toolbox
    toolbox_ = Toolbox()

    # Start ModuleManager and check for modules
    module_manager_ = ModuleManager(config_, toolbox_)
    module_manager_.initialize()

    main(config_, module_manager_)
