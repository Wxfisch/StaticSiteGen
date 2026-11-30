import unittest
from mdnode import BlockType, block_to_block_type, block_to_html_node, markdown_to_blocks


class TestMarkdownToBlocks(unittest.TestCase):
    def test_splits_on_blank_lines_and_preserves_single_newlines(self):
        markdown = "# Title\nFirst line\ncontinued paragraph.\n\nSecond paragraph."

        self.assertEqual(
            markdown_to_blocks(markdown),
            [
                "# Title\nFirst line\ncontinued paragraph.",
                "Second paragraph.",
            ],
        )

    def test_strips_whitespace_from_each_block(self):
        markdown = "  First block  \n\n\tSecond block\t  "

        self.assertEqual(
            markdown_to_blocks(markdown),
            ["First block", "Second block"],
        )

    def test_ignores_repeated_blank_lines(self):
        markdown = "First block\n\n\n\nSecond block"

        self.assertEqual(
            markdown_to_blocks(markdown),
            ["First block", "Second block"],
        )

    def test_empty_or_whitespace_only_input_returns_empty_list(self):
        for markdown in ("", " \t \n\n \t"):
            with self.subTest(markdown=markdown):
                self.assertEqual(markdown_to_blocks(markdown), [])

    def test_preserves_multiline_paragraphs_and_list_blocks(self):
        markdown = """
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(markdown)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )


class TestBlockToHTMLNode(unittest.TestCase):
    def test_block_types_use_expected_html_tags(self):
        cases = [
            ("plain text", "p"),
            ("# heading", "h1"),
            ("- item", "ul"),
            ("1. item", "ol"),
            ("> quote", "blockquote"),
            ("```\ncode\n```", "pre"),
        ]

        for block, expected_tag in cases:
            with self.subTest(block=block):
                self.assertEqual(block_to_html_node(block).tag, expected_tag)

    def test_paragraph_converts_inline_text_nodes(self):
        node = block_to_html_node("plain **bold** text")

        self.assertEqual(
            [child.tag for child in node.children],
            [None, "b", None],
        )


class TestBlockToBlockType(unittest.TestCase):
    def test_headings_require_one_to_six_hashes_space_and_text(self):
        valid_headings = ["# title", "## title", "###### title"]
        invalid_headings = ["####### title", "#title", "# ", "title #"]

        for block in valid_headings:
            with self.subTest(block=block):
                self.assertEqual(block_to_block_type(block), BlockType.HEADING)

        for block in invalid_headings:
            with self.subTest(block=block):
                self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_multiline_fenced_code_requires_opening_and_closing_fences(self):
        valid_code_blocks = [
            "```\nprint('hello')\n```",
            "```\nline one\nline two\n```",
            "```\n\n```",
        ]
        invalid_code_blocks = [
            "```print('hello')\n```",
            "```\nprint('hello')",
            "inline ``` code ```",
        ]

        for block in valid_code_blocks:
            with self.subTest(block=block):
                self.assertEqual(block_to_block_type(block), BlockType.CODE)

        for block in invalid_code_blocks:
            with self.subTest(block=block):
                self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_ordered_lists_start_at_one_and_increment_by_line(self):
        valid_list = "1. first\n2. second\n3. third"
        invalid_lists = [
            "2. first",
            "1. first\n3. third",
            "1. first\n1. repeated",
            "1.first",
        ]

        self.assertEqual(block_to_block_type(valid_list), BlockType.ORDERED_LIST)

        for block in invalid_lists:
            with self.subTest(block=block):
                self.assertEqual(block_to_block_type(block), BlockType.PARAGRAPH)

    def test_empty_block_is_a_paragraph(self):
        self.assertEqual(block_to_block_type(""), BlockType.PARAGRAPH)


if __name__ == "__main__":
    unittest.main()