import re

from htmlnode import HTMLNode
from textnode import TextNode, TextType, text_to_textnodes

def markdown_to_blocks(markdown: str) -> list[str]:
    blocks: list[str] = markdown.split("\n\n")
    return [block.strip() for block in blocks if block.strip()]

class BlockType:
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"
    QUOTE = "quote"
    CODE = "code"

def block_to_block_type(block: str) -> str:
    stripped_block = block.strip()
    if re.fullmatch(r"#{1,6} .+", stripped_block):
        return BlockType.HEADING
    elif stripped_block.startswith("- "):
        return BlockType.UNORDERED_LIST
    elif all(
        re.fullmatch(rf"{expected_number}\. .*", line)
        for expected_number, line in enumerate(stripped_block.splitlines(), start=1)
    ) and stripped_block:
        return BlockType.ORDERED_LIST
    elif stripped_block.startswith(">"):
        return BlockType.QUOTE
    elif re.fullmatch(r"```\r?\n.*\r?\n```", stripped_block, re.DOTALL):
        return BlockType.CODE
    else:
        return BlockType.PARAGRAPH

def markdown_to_html_nodes(markdown: str) -> HTMLNode:
    blocks = markdown_to_blocks(markdown)
    html_nodes = [block_to_html_node(block) for block in blocks]
    return HTMLNode(tag=None, children=html_nodes)

def _text_to_html_nodes(text: str) -> list[HTMLNode]:
    text_nodes = text_to_textnodes(text)
    return [text_node_to_html_node(node) for node in text_nodes]

def block_to_html_node(block: str) -> HTMLNode:
    block_type = block_to_block_type(block)

    if block_type == BlockType.PARAGRAPH:
        return HTMLNode(tag="p", children=_text_to_html_nodes(block))

    if block_type == BlockType.HEADING:
        heading_level = len(block.split(" ")[0])
        heading_text = block[heading_level + 1 :]
        return HTMLNode(
            tag=f"h{heading_level}",
            children=_text_to_html_nodes(heading_text),
        )

    if block_type == BlockType.UNORDERED_LIST:
        items = [line[2:] for line in block.splitlines()]
        children = [
            HTMLNode(tag="li", children=_text_to_html_nodes(item))
            for item in items
        ]
        return HTMLNode(tag="ul", children=children)

    if block_type == BlockType.ORDERED_LIST:
        items = [re.sub(r"^\d+\. ", "", line) for line in block.splitlines()]
        children = [
            HTMLNode(tag="li", children=_text_to_html_nodes(item))
            for item in items
        ]
        return HTMLNode(tag="ol", children=children)

    if block_type == BlockType.QUOTE:
        quote_text = "\n".join(line[2:] for line in block.splitlines())
        return HTMLNode(
            tag="blockquote",
            children=_text_to_html_nodes(quote_text),
        )

    if block_type == BlockType.CODE:
        code_content = re.search(r"```\r?\n(.*)\r?\n```", block, re.DOTALL).group(1)
        return HTMLNode(tag="pre", children=[HTMLNode(tag="code", children=[code_content])])

    raise ValueError(f"Unsupported BlockType: {block_type}")

def text_node_to_html_node(text_node: TextNode) -> HTMLNode:
    if text_node.text_type == TextType.TEXT:
        return HTMLNode(tag=None, value=text_node.text)
    elif text_node.text_type == TextType.BOLD:
        return HTMLNode(tag="b", children=[HTMLNode(tag=None, value=text_node.text)])
    elif text_node.text_type == TextType.ITALIC:
        return HTMLNode(tag="i", children=[HTMLNode(tag=None, value=text_node.text)])
    elif text_node.text_type == TextType.CODE:
        return HTMLNode(tag="code", children=[HTMLNode(tag=None, value=text_node.text)])
    elif text_node.text_type == TextType.LINKS:
        if text_node.url is None:
            raise ValueError("TextNode of type LINKS must have a URL")
        return HTMLNode(
            tag="a",
            children=[HTMLNode(tag=None, value=text_node.text)],
            props={"href": text_node.url},
        )
    elif text_node.text_type == TextType.IMAGES:
        if text_node.url is None:
            raise ValueError("TextNode of type IMAGES must have a URL")
        return HTMLNode(
            tag="img",
            props={"src": text_node.url, "alt": text_node.text},
        )
    else:
        raise ValueError(f"Unsupported TextType: {text_node.text_type}")