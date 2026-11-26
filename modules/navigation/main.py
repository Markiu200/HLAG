from pathlib import PurePath
from importlib import import_module
import os
# Own imports
from lib.imodule import IModule
from lib.module_manager import ModuleManager


def register(module_manager: ModuleManager):
    return PyDocNavigation(module_manager)


class NavItem:
    def __init__(self, parent, nav_type: str, link: str, title: str):
        self.parent = parent
        self.nav_type = nav_type
        self.link = link
        self.title = title
        self.children: list['NavItem'] = []
        self.instances: list = []

    @classmethod
    def copy(cls, other: 'NavItem'):
        new_nav_item = NavItem(
            parent=other.parent,
            nav_type=other.nav_type,
            link=other.link,
            title=other.title,
        )
        new_nav_item.children = list(other.children)
        new_nav_item.instances = list(other.instances)
        return new_nav_item

    def as_string(self):
        # [link, {"hostDir": hostDir, "children": [*children], "type": type, "title": title, "instances": [*instances]}]
        result = "".join(['["',
                          self.link,
                          '", {"hostDir": `', self.parent.metadata.get("hostPath"), '`, "children": [',
                          self.children_as_string(),
                          '], "type": `',
                          self.nav_type,
                          '`, "title": `',
                          self.title,
                          '`, "instances": [',
                          self.instances_as_string(),
                          ']}]'])
        return result

    def children_as_string(self) -> str:
        children_string_list = []
        for child in self.children:
            children_string_list.append(child.as_string())
        return ", ".join(children_string_list)

    def instances_as_string(self) -> str:
        instances_list = []
        for instance in self.instances:
            instances_list.append("".join(['{"module": "', instance.module, '", "id": ', str(instance.ref_id), '}']))
        return ", ".join(instances_list)


class PyDocNavigation(IModule):
    def __init__(self, module_manager: ModuleManager | None = None):
        super().__init__()
        self.module_path = PurePath(__file__).parent
        self.info = {
            "codename": "py_doc_navigation",
            "priority": 15,
            "controller": "null"
        }
        self.module_manager = module_manager
        if self.module_manager:
            self.config = module_manager.config

        # Module work related
        self.nav_tree: NavItem | None = None

    def pm_init(self):
        if self.module_manager:
            # Register prints
            css_path = PurePath(self.module_path, "style.css")
            #############
            self.module_manager.register_print(self.info.get("codename"), css_path, "css", is_file=True, is_delayed=False)
            self.module_manager.register_print(self.info.get("codename"), self.print_js, "js", is_file=False,
                                               is_delayed=True, is_callback=True)
            # Register checks
            nav_separator_check = import_module("navigation.nav_separator_check")
            navigation_meta_check = import_module("navigation.navigation_meta_check")
            self.module_manager.register_check(
                self.info.get("codename"),
                nav_separator_check.NavSeparatorCheck(module_manager=self.module_manager, check_priority=15),
                "post"
            )
            self.module_manager.register_check(
                self.info.get("codename"),
                navigation_meta_check.NavigationMetaCheck(module_manager=self.module_manager, check_priority=15),
                "post"
            )

    def get_metadata(self, value, is_file: bool) -> dict:
        return dict()

    def parse(self, value, metadata: dict, is_file: bool) -> dict:
        return dict()

    #
    #   Logics
    #

    def build(self):
        structure_scanner = self.module_manager.toolbox.structure_scanner
        # Create root element
        root = structure_scanner.root_node
        title = root.metadata.get("title") if root.metadata.get("title") else root.path.name
        link = root.metadata.get("relPath")
        nav_root = NavItem(parent=root, nav_type="root", title=title, link=link)
        self.collect_refs(root, nav_root)
        self.nav_tree = nav_root
        # Scan
        self._scan(root, self.nav_tree)

    def is_branching(self, node) -> bool:
        for child in node.get_children():
            if os.path.isdir(str(child.path)):
                return True
        return False

    def collect_refs(self, node, nav_item: NavItem):
        for child in node.get_children():
            if not child.has_attribute("escaped") and child.ref and os.path.isfile(child.path):
                nav_item.instances.append(child.ref)

    def _scan(self, parent, nav_item):
        for node in parent.children:
            if os.path.isdir(str(node.path)) and not node.has_attribute("escaped"):

                if self.is_branching(node):  # If directory and has children directories - Branch item
                    title = node.metadata.get("title") if node.metadata.get("title") else node.path.name
                    link = node.metadata.get("relPath")
                    new_item = NavItem(parent=node, nav_type="branch", link=link, title=title)
                    nav_item.children.append(new_item)
                    self.collect_refs(node, new_item)
                    self._scan(node, new_item)

                else:  # If directory and has no children - Leaf item
                    title = node.metadata.get("title") if node.metadata.get("title") else node.path.name
                    link = node.metadata.get("relPath")
                    new_item = NavItem(parent=node, nav_type="leaf", link=link, title=title)
                    nav_item.children.append(new_item)
                    self.collect_refs(node, new_item)

            if os.path.isdir(str(node.path)) and node.has_attribute("escaped") and node.metadata.get("nav-separator"):
                # If file and is escaped - Separator item
                title = node.metadata.get("nav-separator") if node.metadata.get("nav-separator") else node.path.name
                link = node.metadata.get("relPath")
                new_item = NavItem(parent=node, nav_type="separator", link=link, title=title)
                nav_item.children.append(new_item)

            if os.path.isfile(str(node.path)) and not node.has_attribute("escaped") and node.metadata.get("nav-header"):
                # If file and is not escaped - Header item. It is supposed to scroll to that position after being clicked
                title = node.metadata.get("title") if node.metadata.get("title") else node.path.name
                link = node.metadata.get("relPath")
                new_item = NavItem(parent=node, nav_type="header", link=link, title=title)
                nav_item.children.append(new_item)

    def separate_home(self) -> list[NavItem]:
        home = NavItem.copy(self.nav_tree)
        rest = home.children
        home.children = []
        outline = [home, *rest]
        return outline

    def as_js_map(self):
        outline_as_string = ", ".join((item.as_string() for item in self.separate_home()))
        return "".join(['static menuMap = new Map([', outline_as_string, ']);\n'])

    def print_js(self):
        self.build()
        #
        with open(PurePath(PurePath(__file__).parent, r"js.js")) as f:
            content = f.read()
            content = content.replace("//PLACEHOLDER_FOR_MENUMAP", self.as_js_map())
            return content
