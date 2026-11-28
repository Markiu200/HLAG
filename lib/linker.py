import ast
from pathlib import PurePath
# Own imports
if __name__ == '__main__':
    from sys import path as sys_path
    sys_path.append(str(PurePath(__file__).parent.parent))
from lib.models import Ref


class LinkRecord:
    def __init__(self, link: str, rel_path: str, rel_ref: Ref, host_path: str, host_ref: Ref):
        self.link = link
        self.rel_path = rel_path
        self.rel_ref = rel_ref
        self.host_path = host_path
        self.host_ref = host_ref
        #
        self.rel_ref_string = "null"
        if rel_ref:
            self.rel_ref_string = "".join(['{"module": `', self.rel_ref.module, '`, "id": ', str(self.rel_ref.ref_id), '}'])
        self.host_ref_string = "null"
        if host_ref:
            self.host_ref_string = "".join(['{"module": `', self.host_ref.module, '`, "id": ', str(self.host_ref.ref_id), '}'])

    def as_json(self):
        # ["link", {"subject": {"relPath": "relPath", "linkRef": {"module": "module", "id": id}}, "host": {"hostPath": "hostPath", "hostRef": {"module": "module", "id": id}}}]
        return "".join(['["', self.link, '", {',
                        '"subject": {"relPath": `', self.rel_path, '`, "relRef": ', self.rel_ref_string, '}, ',
                        '"host": {"hostPath": `', self.host_path, '`, "hostRef": ', self.host_ref_string, '}}]'])


class Linker:
    def __init__(self):
        self.link_map: list[LinkRecord] = []

    def pair_directories(self, root_node):
        self._pair_directories_loop(root_node)
        for node in root_node:
            self._pair_directories_loop(node)

    def _pair_directories_loop(self, document_node):
        """"""
        if document_node.has_attribute("directory"):
            host_path = document_node.metadata.get("hostPath", None)
            rel_path = document_node.metadata.get("relPath", None)
            rel_link = document_node.metadata.get("relLink", None)
            if host_path:
                self.link_map.append(LinkRecord(
                    link=host_path,
                    rel_path=rel_path,
                    rel_ref=document_node.ref,
                    host_path=host_path,
                    host_ref=document_node.ref
                ))
                if rel_link:
                    self.link_map.append(LinkRecord(
                        link=rel_link,
                        rel_path=rel_path,
                        rel_ref=document_node.ref,
                        host_path=host_path,
                        host_ref=document_node.ref
                    ))

    def pair_files(self, records: list):
        links = dict()
        hosts = dict()
        for instance in records:
            entry_meta = instance.get("meta")
            if isinstance(entry_meta, str):  # Try to translate str into dict, if metadata is saved as str
                try:
                    entry_meta = ast.literal_eval(entry_meta)
                except ValueError or TypeError or SyntaxError or MemoryError or RecursionError:
                    continue
            #
            host_path = entry_meta.get("hostPath", None)
            rel_path = entry_meta.get("relPath", None)
            rel_link = entry_meta.get("relLink", None)
            # All rel_links and rel_paths go to one dict, and all their hosts to another, for easier substitution later
            if rel_path:
                links[rel_path] = {"host_path": host_path, "instance": instance}
            if rel_link:
                links[rel_link] = {"host_path": host_path, "instance": instance}
            if host_path:
                hosts[host_path] = instance
            #
        for link, data in links.items():
            entry_meta = data["instance"].get("meta")
            if isinstance(entry_meta, str):  # Try to translate str into dict, if metadata is saved as str
                try:
                    entry_meta = ast.literal_eval(entry_meta)
                except ValueError or TypeError or SyntaxError or MemoryError or RecursionError:
                    continue
            #
            host_of_link = hosts.get(data["host_path"])
            rel_path = entry_meta.get("relPath")
            if not rel_path:
                rel_path = link
            rel_ref_mod = data["instance"]["module"]
            rel_ref_id = data["instance"]["id"]
            rel_ref = Ref(rel_ref_mod, rel_ref_id)
            #
            host_path = data["host_path"]
            host_ref_mod = host_of_link.get("module")
            host_ref_id = host_of_link.get("id")
            host_ref = Ref(host_ref_mod, host_ref_id)
            #
            self.link_map.append(LinkRecord(
                link=link,
                rel_path=rel_path,
                rel_ref=rel_ref,
                host_path=host_path,
                host_ref=host_ref
            ))

    ###########
    # Getters #
    ###########

    def print_js(self, root_node, cm_records: list) -> str:
        self.pair_files(cm_records)
        self.pair_directories(root_node)
        pairs_combined = ", ".join((pair.as_json() for pair in self.link_map))
        result = "".join(['static linkMap = new Map([', pairs_combined, ']);\n'])
        return result
        #
        # with open(PurePath(PurePath(__file__).parent, r"linker.js")) as f:
        #     lines = f.readlines()
        #     for line in lines:
        #         if "//PLACEHOLDER_FOR_LINKMAP" in line:
        #             parts = line.split("//PLACEHOLDER_FOR_LINKMAP")
        #             yield "".join([parts[0], result])
        #         else:
        #             yield line


__all__ = ["Linker"]

if __name__ == '__main__':
    pass
