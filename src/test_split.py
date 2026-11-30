import unittest
from split import extract_markdown_images, extract_markdown_links, split_nodes_delimiter, split_nodes_image, split_nodes_link
from textnode import TextNode, TextType

class TestSplitNodesDelimiter(unittest.TestCase):
    def test_splits_plain_text_for_formatting_types(self):
        cases = [
            ("This is `code` text", "`", TextType.CODE, [
                TextNode("This is ", TextType.TEXT),
                TextNode("code", TextType.CODE),
                TextNode(" text", TextType.TEXT),
            ]),
            ("This is **bold** text", "**", TextType.BOLD, [
                TextNode("This is ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
                TextNode(" text", TextType.TEXT),
            ]),
            ("This is _italic_ text", "_", TextType.ITALIC, [
                TextNode("This is ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" text", TextType.TEXT),
            ]),
        ]

        for text, delimiter, text_type, expected in cases:
            with self.subTest(text_type=text_type):
                self.assertEqual(
                    split_nodes_delimiter([TextNode(text, TextType.TEXT)], delimiter, text_type),
                    expected,
                )

    def test_plain_text_without_delimiters_stays_plain(self):
        node = TextNode("plain text", TextType.TEXT)
        self.assertEqual(
            split_nodes_delimiter([node], "**", TextType.BOLD),
            [node],
        )

    def test_non_plain_nodes_are_preserved_as_is(self):
        nodes = [
            TextNode("already bold", TextType.BOLD),
            TextNode("already italic", TextType.ITALIC),
            TextNode("already code", TextType.CODE),
        ]

        result = split_nodes_delimiter(nodes, "**", TextType.BOLD)

        self.assertEqual(result, nodes)
        for actual, expected in zip(result, nodes):
            self.assertIs(actual, expected)

    def test_missing_arguments_raise_type_error(self):
        with self.assertRaises(TypeError):
            split_nodes_delimiter()  # type: ignore[call-arg]

    def test_missing_closing_delimiter_raises_value_error(self):
        node = TextNode("This is **bold", TextType.TEXT)
        with self.assertRaisesRegex(ValueError, "Missing closing delimiter"):
            split_nodes_delimiter([node], "**", TextType.BOLD)

class TestExtractMarkdownImages(unittest.TestCase):
    def test_extracts_image_alt_text_and_url(self):
        text = "![first image](https://example.com/image1) and ![second image](https://example.com/image2)"

        images = extract_markdown_images(text)

        self.assertEqual(
            [(image.text, image.url) for image in images],
            [
                ("first image", "https://example.com/image1"),
                ("second image", "https://example.com/image2"),
            ],
        )
        self.assertTrue(all(image.text_type == TextType.IMAGES for image in images))

    def test_ignores_malformed_images_and_missing_delimiters(self):
        malformed_inputs = [
            "![alt text(https://example.com)",
            "![alt text](https://example.com",
            "![alt text https://example.com)",
            "!alt text](https://example.com)",
        ]

        for text in malformed_inputs:
            with self.subTest(text=text):
                self.assertEqual(extract_markdown_images(text), [])

    def test_no_images_returns_empty_list(self):
        self.assertEqual(extract_markdown_images("plain text"), [])

class TestExtractMarkdownLinks(unittest.TestCase):
    def test_extracts_anchor_text_and_url(self):
        text = "[first link](https://example.com/link1) and [second link](https://example.com/link2)"

        links = extract_markdown_links(text)

        self.assertEqual(
            [(link.text, link.url) for link in links],
            [
                ("first link", "https://example.com/link1"),
                ("second link", "https://example.com/link2"),
            ],
        )
        self.assertTrue(all(link.text_type == TextType.LINKS for link in links))

    def test_ignores_markdown_images(self):
        links = extract_markdown_links(
            "![image](https://example.com) and [anchor](https://example.com)"
        )

        self.assertEqual(
            [(link.text, link.url) for link in links],
            [("anchor", "https://example.com")],
        )

    def test_ignores_malformed_links_and_missing_delimiters(self):
        malformed_inputs = [
            "[anchor text(https://example.com)",
            "[anchor text](https://example.com",
            "[anchor text https://example.com)",
            "anchor text](https://example.com)",
        ]

        for text in malformed_inputs:
            with self.subTest(text=text):
                self.assertEqual(extract_markdown_links(text), [])

    def test_no_links_returns_empty_list(self):
        self.assertEqual(extract_markdown_links("plain text"), [])

class TestSplitNodesImage(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGES, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second image", TextType.IMAGES, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_splits_images_at_start_and_end(self):
        node = TextNode(
            "![first](https://example.com/first.png)middle![last](https://example.com/last.png)",
            TextType.TEXT,
        )

        self.assertEqual(
            split_nodes_image([node]),
            [
                TextNode("first", TextType.IMAGES, "https://example.com/first.png"),
                TextNode("middle", TextType.TEXT),
                TextNode("last", TextType.IMAGES, "https://example.com/last.png"),
            ],
        )

    def test_plain_text_without_images_is_preserved(self):
        node = TextNode("plain text", TextType.TEXT)

        result = split_nodes_image([node])

        self.assertEqual(result, [node])
        self.assertIs(result[0], node)

    def test_malformed_image_is_preserved(self):
        node = TextNode("![image](https://example.com/image.png", TextType.TEXT)

        self.assertEqual(split_nodes_image([node]), [node])

    def test_non_plain_node_is_preserved(self):
        node = TextNode("already bold", TextType.BOLD)

        result = split_nodes_image([node])

        self.assertEqual(result, [node])
        self.assertIs(result[0], node)

    def test_missing_argument_raises_type_error(self):
        with self.assertRaises(TypeError):
            split_nodes_image()  # type: ignore[call-arg]

class TestSplitNodesLink(unittest.TestCase):
    def test_splits_links_at_start_and_end(self):
        node = TextNode(
            "[first](https://example.com/first)middle[last](https://example.com/last)",
            TextType.TEXT,
        )

        self.assertEqual(
            split_nodes_link([node]),
            [
                TextNode("first", TextType.LINKS, "https://example.com/first"),
                TextNode("middle", TextType.TEXT),
                TextNode("last", TextType.LINKS, "https://example.com/last"),
            ],
        )

    def test_plain_text_without_links_is_preserved(self):
        node = TextNode("plain text", TextType.TEXT)

        result = split_nodes_link([node])

        self.assertEqual(result, [node])
        self.assertIs(result[0], node)

    def test_malformed_link_is_preserved(self):
        node = TextNode("[link](https://example.com/link", TextType.TEXT)

        self.assertEqual(split_nodes_link([node]), [node])

    def test_non_plain_node_is_preserved(self):
        node = TextNode("already bold", TextType.BOLD)

        result = split_nodes_link([node])

        self.assertEqual(result, [node])
        self.assertIs(result[0], node)

    def test_missing_argument_raises_type_error(self):
        with self.assertRaises(TypeError):
            split_nodes_link()  # type: ignore[call-arg]

if __name__ == "__main__":
    unittest.main()