"""
Analisador Léxico (Scanner) para C++
"""

import re
from enum import Enum
from typing import List, NamedTuple


class TokenType(Enum):
    """Tipos de tokens reconhecidos pelo analisador léxico"""

    # Palavras-chave (keywords)
    INT = "INT"
    FLOAT = "FLOAT"
    DOUBLE = "DOUBLE"
    CHAR = "CHAR"
    BOOL = "BOOL"
    STRING = "STRING"
    VOID = "VOID"
    MAIN = "MAIN"
    IF = "IF"
    ELSE = "ELSE"
    WHILE = "WHILE"
    FOR = "FOR"
    DO = "DO"
    BREAK = "BREAK"
    CONTINUE = "CONTINUE"
    RETURN = "RETURN"

    # Identificadores e literais
    IDENTIFIER = "IDENTIFIER"
    INTEGER_LITERAL = "INTEGER_LITERAL"
    FLOAT_LITERAL = "FLOAT_LITERAL"
    STRING_LITERAL = "STRING_LITERAL"
    CHAR_LITERAL = "CHAR_LITERAL"
    BOOLEAN_LITERAL = "BOOLEAN_LITERAL"

    # Operadores
    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    MODULO = "MODULO"
    ASSIGN = "ASSIGN"
    EQUAL = "EQUAL"
    NOT_EQUAL = "NOT_EQUAL"
    LESS = "LESS"
    GREATER = "GREATER"
    LESS_EQUAL = "LESS_EQUAL"
    GREATER_EQUAL = "GREATER_EQUAL"
    AND = "AND"
    OR = "OR"
    NOT = "NOT"
    INCREMENT = "INCREMENT"
    DECREMENT = "DECREMENT"
    SHIFT_LEFT = "SHIFT_LEFT"
    SHIFT_RIGHT = "SHIFT_RIGHT"
    SCOPE_RESOLUTION = "SCOPE_RESOLUTION"

    # Delimitadores
    SEMICOLON = "SEMICOLON"
    COMMA = "COMMA"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    LBRACE = "LBRACE"
    RBRACE = "RBRACE"
    COLON = "COLON"

    # Outros
    PREPROCESSOR = "PREPROCESSOR"
    EOF = "EOF"


class Token(NamedTuple):
    type: TokenType
    value: str
    line: int
    column: int


class LexicalError(Exception):
    def __init__(self, message: str, line: int, column: int):
        super().__init__(f"Erro léxico na linha {line}, coluna {column}: {message}")
        self.message = message
        self.line = line
        self.column = column


class Lexer:
    """Analisador léxico para C++"""

    def __init__(self):
        self.keywords = {
            "int": TokenType.INT,
            "float": TokenType.FLOAT,
            "double": TokenType.DOUBLE,
            "char": TokenType.CHAR,
            "bool": TokenType.BOOL,
            "string": TokenType.STRING,
            "void": TokenType.VOID,
            "main": TokenType.MAIN,
            "if": TokenType.IF,
            "else": TokenType.ELSE,
            "while": TokenType.WHILE,
            "for": TokenType.FOR,
            "do": TokenType.DO,
            "break": TokenType.BREAK,
            "continue": TokenType.CONTINUE,
            "return": TokenType.RETURN,
        }

        self.boolean_literals = {"true", "false"}

        self.two_char_operators = {
            "==": TokenType.EQUAL,
            "!=": TokenType.NOT_EQUAL,
            "<=": TokenType.LESS_EQUAL,
            ">=": TokenType.GREATER_EQUAL,
            "&&": TokenType.AND,
            "||": TokenType.OR,
            "++": TokenType.INCREMENT,
            "--": TokenType.DECREMENT,
            "<<": TokenType.SHIFT_LEFT,
            ">>": TokenType.SHIFT_RIGHT,
            "::": TokenType.SCOPE_RESOLUTION,
        }

        self.single_char_operators = {
            "+": TokenType.PLUS,
            "-": TokenType.MINUS,
            "*": TokenType.MULTIPLY,
            "/": TokenType.DIVIDE,
            "%": TokenType.MODULO,
            "=": TokenType.ASSIGN,
            "<": TokenType.LESS,
            ">": TokenType.GREATER,
            "!": TokenType.NOT,
        }

        self.delimiters = {
            ";": TokenType.SEMICOLON,
            ",": TokenType.COMMA,
            "(": TokenType.LPAREN,
            ")": TokenType.RPAREN,
            "{": TokenType.LBRACE,
            "}": TokenType.RBRACE,
            ":": TokenType.COLON,
        }

        self.identifier_pattern = re.compile(r"[a-zA-Z_][a-zA-Z0-9_]*")
        self.integer_pattern = re.compile(r"[0-9]+")
        self.float_pattern = re.compile(r"[0-9]+\.[0-9]+")
        self.string_pattern = re.compile(r'"([^"\\]|\\.)*"')
        self.char_pattern = re.compile(r"'([^'\\]|\\.)'")
        self.preprocessor_pattern = re.compile(r"#\s*(include|define)\b[^\n]*")

    def tokenize(self, source_code: str) -> List[Token]:
        tokens: List[Token] = []
        lines = source_code.splitlines()
        if not lines:
            lines = [""]

        for line_num, line in enumerate(lines, 1):
            column = 1
            stripped = line.lstrip()

            if stripped.startswith("#"):
                hash_index = line.index("#")
                match = self.preprocessor_pattern.match(line, hash_index)
                if not match:
                    # Verifica se é # seguido de algo diferente de include ou define
                    after_hash = line[hash_index+1:].lstrip()
                    if not (after_hash.startswith("include") or after_hash.startswith("define")):
                        raise LexicalError("Diretiva de pré-processador inválida (apenas #include ou #define são permitidos)", line_num, hash_index + 1)
                    else:
                        # Se for include ou define, mas não bate a regex, erro de sintaxe
                        raise LexicalError("Sintaxe inválida na diretiva de pré-processador", line_num, hash_index + 1)
                directive = match.group(0).strip()
                tokens.append(Token(TokenType.PREPROCESSOR, directive, line_num, hash_index + 1))
                continue

            i = 0
            while i < len(line):
                ch = line[i]

                if ch.isspace():
                    i += 1
                    column += 1
                    continue

                if line[i:i + 2] == "//":
                    break

                two_char = line[i:i + 2]
                if two_char in self.two_char_operators:
                    tokens.append(Token(self.two_char_operators[two_char], two_char, line_num, column))
                    i += 2
                    column += 2
                    continue

                if ch == '"':
                    match = self.string_pattern.match(line, i)
                    if not match:
                        raise LexicalError("String não fechada", line_num, column)
                    lexeme = match.group(0)
                    tokens.append(Token(TokenType.STRING_LITERAL, lexeme, line_num, column))
                    length = len(lexeme)
                    i += length
                    column += length
                    continue

                if ch == "'":
                    match = self.char_pattern.match(line, i)
                    if not match:
                        raise LexicalError("Caractere não fechado", line_num, column)
                    lexeme = match.group(0)
                    tokens.append(Token(TokenType.CHAR_LITERAL, lexeme, line_num, column))
                    length = len(lexeme)
                    i += length
                    column += length
                    continue

                if ch.isdigit():
                    float_match = self.float_pattern.match(line, i)
                    if float_match:
                        lexeme = float_match.group(0)
                        tokens.append(Token(TokenType.FLOAT_LITERAL, lexeme, line_num, column))
                        length = len(lexeme)
                        i += length
                        column += length
                        continue

                    int_match = self.integer_pattern.match(line, i)
                    if int_match:
                        lexeme = int_match.group(0)
                        tokens.append(Token(TokenType.INTEGER_LITERAL, lexeme, line_num, column))
                        length = len(lexeme)
                        i += length
                        column += length
                        continue

                if ch.isalpha() or ch == "_":
                    match = self.identifier_pattern.match(line, i)
                    if match:
                        lexeme = match.group(0)
                        if lexeme in self.boolean_literals:
                            token_type = TokenType.BOOLEAN_LITERAL
                        else:
                            token_type = self.keywords.get(lexeme, TokenType.IDENTIFIER)
                        tokens.append(Token(token_type, lexeme, line_num, column))
                        length = len(lexeme)
                        i += length
                        column += length
                        continue

                if ch in self.single_char_operators:
                    tokens.append(Token(self.single_char_operators[ch], ch, line_num, column))
                    i += 1
                    column += 1
                    continue

                if ch in self.delimiters:
                    tokens.append(Token(self.delimiters[ch], ch, line_num, column))
                    i += 1
                    column += 1
                    continue

                raise LexicalError(f"Caracter não reconhecido: '{ch}'", line_num, column)

        tokens.append(Token(TokenType.EOF, "", len(lines), (len(lines[-1]) + 1) if lines else 1))
        return tokens

    def print_tokens(self, tokens: List[Token]) -> None:
        print("\n" + "=" * 80)
        print("TABELA DE TOKENS")
        print("=" * 80)
        print(f"{'Token':<20} {'Lexema':<25} {'Linha':<6} {'Coluna':<6}")
        print("-" * 80)

        for token in tokens:
            lexeme = token.value
            if token.type == TokenType.EOF:
                lexeme = "<EOF>"
            print(f"{token.type.value:<20} {lexeme:<25} {token.line:<6} {token.column:<6}")

        print("=" * 80)


def main() -> None:
    sample_code = """
    #includase <iostream>

    int main() {
        int contador = 0;
        double media = 12.5;
        char inicial = 'A';
        bool ativo = true;

        for (int i = 0; i < 3; ++i) {
            contador += i;
        }

        if (contador >= 3 && ativo) {
            std::cout << "Ativo";
        } else {
            std::cout << "Inativo";
        }

        return contador;
    }
    """

    lexer = Lexer()
    try:
        tokens = lexer.tokenize(sample_code)
        lexer.print_tokens(tokens)
    except LexicalError as error:
        print(error)


if __name__ == "__main__":
    main()