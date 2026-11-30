from textnode import TextNode, TextType
import re


def split_nodes_delimiter(old_nodes: list[TextNode], delimiter: str, text_type: TextType) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue

        parts = node.text.split(delimiter)
        if len(parts) % 2 == 0:
            raise ValueError(f"Missing closing delimiter: {delimiter}")

        for i, part in enumerate(parts):
            if part:
                part_type = text_type if i % 2 else TextType.TEXT
                new_nodes.append(TextNode(part, part_type, node.url))
    return new_nodes

def extract_markdown_images(text: str) -> list[TextNode]:
    pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(pattern, text)
    image_nodes = [TextNode(alt_text, TextType.IMAGES, url) for alt_text, url in matches]
    return image_nodes

def extract_markdown_links(text: str) -> list[TextNode]:
    pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(pattern, text)
    link_nodes = [TextNode(link_text, TextType.LINKS, url) for link_text, url in matches]
    return link_nodes

def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue

        image_nodes = extract_markdown_images(node.text)
        if not image_nodes:
            new_nodes.append(node)
            continue

        last_index = 0
        for image_node in image_nodes:
            start_index = node.text.find(f"![{image_node.text}]({image_node.url})", last_index)
            if start_index > last_index:
                new_nodes.append(TextNode(node.text[last_index:start_index], TextType.TEXT, node.url))
            new_nodes.append(image_node)
            last_index = start_index + len(f"![{image_node.text}]({image_node.url})")

        if last_index < len(node.text):
            new_nodes.append(TextNode(node.text[last_index:], TextType.TEXT, node.url))

    return new_nodes

def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []
    for node in old_nodes:
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue

        link_nodes = extract_markdown_links(node.text)
        if not link_nodes:
            new_nodes.append(node)
            continue

        last_index = 0
        for link_node in link_nodes:
            start_index = node.text.find(f"[{link_node.text}]({link_node.url})", last_index)
            if start_index > last_index:
                new_nodes.append(TextNode(node.text[last_index:start_index], TextType.TEXT, node.url))
            new_nodes.append(link_node)
            last_index = start_index + len(f"[{link_node.text}]({link_node.url})")

        if last_index < len(node.text):
            new_nodes.append(TextNode(node.text[last_index:], TextType.TEXT, node.url))

    return new_nodes