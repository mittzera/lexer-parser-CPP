"""
Analisador Sintático (Parser) para C++
Disciplina: Autômatos e Compiladores

Gramática Livre de Contexto (resumo):

programa           ::= diretivas_pre | funcao_main
funcao_main        ::= INT MAIN LPAREN RPAREN bloco
bloco              ::= LBRACE declaracoes RBRACE
declaracoes        ::= declaracao declaracoes | ε

declaracao         ::= declaracao_variavel
                     | comando_if
                     | comando_while
                     | comando_for
                     | comando_return
                     | bloco
                     | expressao SEMICOLON

declaracao_variavel ::= tipo IDENTIFIER (ASSIGN expressao)? SEMICOLON
tipo                ::= INT | FLOAT | DOUBLE | CHAR | BOOL | STRING

comando_if         ::= IF LPAREN expressao RPAREN bloco (ELSE bloco)?
comando_while      ::= WHILE LPAREN expressao RPAREN bloco
comando_for        ::= FOR LPAREN initializacao? SEMICOLON expressao? SEMICOLON expressao? RPAREN bloco
comando_return     ::= RETURN expressao? SEMICOLON

expressao          ::= atribuicao
atribuicao         ::= identificador ASSIGN atribuicao | expressao_logica
expressao_logica   ::= expressao_logica OR expressao_logica
                     | expressao_logica AND expressao_logica
                     | expressao_relacional
expressao_relacional ::= expressao_relacional op_relacional expressao_relacional
                       | expressao_shift
expressao_shift    ::= expressao_shift (SHIFT_LEFT | SHIFT_RIGHT) expressao_shift
                     | expressao_aditiva
expressao_aditiva  ::= expressao_aditiva (PLUS | MINUS) expressao_aditiva | expressao_multiplicativa
expressao_multiplicativa ::= expressao_multiplicativa (MULTIPLY | DIVIDE | MODULO) expressao_multiplicativa
                           | expressao_unaria
expressao_unaria   ::= (PLUS | MINUS | NOT | INCREMENT | DECREMENT) expressao_unaria | primario
primario           ::= literal | identificador | LPAREN expressao RPAREN
identificador      ::= IDENTIFIER (SCOPE_RESOLUTION IDENTIFIER)*
"""

from __future__ import annotations

from typing import List, Optional

from lexer import Lexer, Token, TokenType


class ASTNode:
    """Classe base para nós da Árvore Sintática Abstrata"""


class Programa(ASTNode):
    def __init__(self, funcao_main: "FuncaoMain") -> None:
        self.funcao_main = funcao_main


class FuncaoMain(ASTNode):
    def __init__(self, bloco: "Bloco") -> None:
        self.bloco = bloco


class Bloco(ASTNode):
    def __init__(self, declaracoes: List[ASTNode]) -> None:
        self.declaracoes = declaracoes


class DeclaracaoVariavel(ASTNode):
    def __init__(self, tipo: str, identificador: str, inicializador: Optional[ASTNode]) -> None:
        self.tipo = tipo
        self.identificador = identificador
        self.inicializador = inicializador


class ComandoIf(ASTNode):
    def __init__(self, condicao: ASTNode, bloco_then: ASTNode, bloco_else: Optional[ASTNode]) -> None:
        self.condicao = condicao
        self.bloco_then = bloco_then
        self.bloco_else = bloco_else


class ComandoWhile(ASTNode):
    def __init__(self, condicao: ASTNode, bloco: ASTNode) -> None:
        self.condicao = condicao
        self.bloco = bloco


class ForLoop(ASTNode):
    def __init__(self, inicializador: Optional[ASTNode], condicao: Optional[ASTNode], incremento: Optional[ASTNode], bloco: ASTNode) -> None:
        self.inicializador = inicializador
        self.condicao = condicao
        self.incremento = incremento
        self.bloco = bloco


class ComandoReturn(ASTNode):
    def __init__(self, expressao: Optional[ASTNode]) -> None:
        self.expressao = expressao


class ExpressionStatement(ASTNode):
    def __init__(self, expressao: ASTNode) -> None:
        self.expressao = expressao


class AssignmentExpression(ASTNode):
    def __init__(self, alvo: ASTNode, valor: ASTNode) -> None:
        self.alvo = alvo
        self.valor = valor


class BinaryExpression(ASTNode):
    def __init__(self, operador: str, esquerda: ASTNode, direita: ASTNode) -> None:
        self.operador = operador
        self.esquerda = esquerda
        self.direita = direita


class UnaryExpression(ASTNode):
    def __init__(self, operador: str, operando: ASTNode) -> None:
        self.operador = operador
        self.operando = operando


class QualifiedIdentifier(ASTNode):
    def __init__(self, partes: List[str]) -> None:
        self.partes = partes


class Literal(ASTNode):
    def __init__(self, valor, tipo: str) -> None:
        self.valor = valor
        self.tipo = tipo


class SyntaxError(Exception):
    def __init__(self, message: str, token: Token):
        self.message = message
        self.token = token
        super().__init__(f"Erro sintático na linha {token.line}, coluna {token.column}: {message}")


class Parser:
    """Analisador sintático descendente recursivo para C++"""

    TYPE_TOKENS = {
        TokenType.INT,
        TokenType.FLOAT,
        TokenType.DOUBLE,
        TokenType.CHAR,
        TokenType.BOOL,
        TokenType.STRING,
    }

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.current = 0

    # ------------------------------------------------------------------
    # Utilidades básicas
    # ------------------------------------------------------------------
    def is_at_end(self) -> bool:
        return self.peek().type == TokenType.EOF

    def peek(self) -> Token:
        return self.tokens[self.current]

    def peek_next(self) -> Token:
        if self.current + 1 < len(self.tokens):
            return self.tokens[self.current + 1]
        return self.tokens[-1]

    def advance(self) -> Token:
        token = self.peek()
        if not self.is_at_end():
            self.current += 1
        return token

    def check(self, *token_types: TokenType) -> bool:
        return self.peek().type in token_types

    def match(self, *token_types: TokenType) -> bool:
        if self.check(*token_types):
            self.advance()
            return True
        return False

    def consume(self, token_type: TokenType, message: str) -> Token:
        if self.check(token_type):
            return self.advance()
        raise SyntaxError(message, self.peek())

    # ------------------------------------------------------------------
    # Entrada principal
    # ------------------------------------------------------------------
    def parse(self) -> Optional[Programa]:
        try:
            while self.match(TokenType.PREPROCESSOR):
                pass
            funcao_main = self.parse_funcao_main()
            self.consume(TokenType.EOF, "Esperado fim do arquivo")
            return Programa(funcao_main)
        except SyntaxError as error:
            print(f"ERRO DE SINTAXE: {error}")
            return None

    def parse_funcao_main(self) -> FuncaoMain:
        self.consume(TokenType.INT, "Função main deve retornar int")
        self.consume(TokenType.MAIN, "Esperado 'main'")
        self.consume(TokenType.LPAREN, "Esperado '(' após 'main'")
        self.consume(TokenType.RPAREN, "Esperado ')' após '(' em 'main'")
        bloco = self.parse_bloco()
        return FuncaoMain(bloco)

    def parse_bloco(self) -> Bloco:
        self.consume(TokenType.LBRACE, "Esperado '{' para iniciar bloco")
        declaracoes: List[ASTNode] = []

        while not self.check(TokenType.RBRACE) and not self.is_at_end():
            if self.match(TokenType.PREPROCESSOR):
                continue
            declaracao = self.parse_declaracao()
            if declaracao is not None:
                declaracoes.append(declaracao)

        self.consume(TokenType.RBRACE, "Esperado '}' para finalizar bloco")
        return Bloco(declaracoes)

    def parse_declaracao(self) -> Optional[ASTNode]:
        if self.match(TokenType.SEMICOLON):
            return None

        if self.check(*self.TYPE_TOKENS):
            return self.parse_declaracao_variavel()

        if self.check(TokenType.IF):
            return self.parse_comando_if()

        if self.check(TokenType.WHILE):
            return self.parse_comando_while()

        if self.check(TokenType.FOR):
            return self.parse_comando_for()

        if self.check(TokenType.RETURN):
            return self.parse_comando_return()

        if self.check(TokenType.LBRACE):
            return self.parse_bloco()

        return self.parse_expression_statement()

    def parse_declaracao_variavel(self, expect_semicolon: bool = True) -> DeclaracaoVariavel:
        tipo_token = self.advance()
        identificador = self.consume(TokenType.IDENTIFIER, "Esperado nome de variável")

        inicializador: Optional[ASTNode] = None
        if self.match(TokenType.ASSIGN):
            inicializador = self.parse_expression()

        if expect_semicolon:
            self.consume(TokenType.SEMICOLON, "Esperado ';' após declaração de variável")

        return DeclaracaoVariavel(tipo_token.value.lower(), identificador.value, inicializador)

    def parse_comando_if(self) -> ComandoIf:
        self.consume(TokenType.IF, "Esperado 'if'")
        self.consume(TokenType.LPAREN, "Esperado '(' após 'if'")
        condicao = self.parse_expression()
        self.consume(TokenType.RPAREN, "Esperado ')' após condição do if")
        bloco_then = self.parse_bloco()
        bloco_else = None
        if self.match(TokenType.ELSE):
            bloco_else = self.parse_bloco()
        return ComandoIf(condicao, bloco_then, bloco_else)

    def parse_comando_while(self) -> ComandoWhile:
        self.consume(TokenType.WHILE, "Esperado 'while'")
        self.consume(TokenType.LPAREN, "Esperado '(' após 'while'")
        condicao = self.parse_expression()
        self.consume(TokenType.RPAREN, "Esperado ')' após condição do while")
        bloco = self.parse_bloco()
        return ComandoWhile(condicao, bloco)

    def parse_comando_for(self) -> ForLoop:
        self.consume(TokenType.FOR, "Esperado 'for'")
        self.consume(TokenType.LPAREN, "Esperado '(' após 'for'")

        inicializador: Optional[ASTNode] = None
        if not self.check(TokenType.SEMICOLON):
            if self.check(*self.TYPE_TOKENS):
                inicializador = self.parse_declaracao_variavel(expect_semicolon=False)
            else:
                inicializador = ExpressionStatement(self.parse_expression())
        self.consume(TokenType.SEMICOLON, "Esperado ';' após inicialização do for")

        condicao: Optional[ASTNode] = None
        if not self.check(TokenType.SEMICOLON):
            condicao = self.parse_expression()
        self.consume(TokenType.SEMICOLON, "Esperado ';' após condição do for")

        incremento: Optional[ASTNode] = None
        if not self.check(TokenType.RPAREN):
            incremento = ExpressionStatement(self.parse_expression())
        self.consume(TokenType.RPAREN, "Esperado ')' após cláusulas do for")

        bloco = self.parse_bloco()
        return ForLoop(inicializador, condicao, incremento, bloco)

    def parse_comando_return(self) -> ComandoReturn:
        self.consume(TokenType.RETURN, "Esperado 'return'")
        expressao: Optional[ASTNode] = None
        if not self.check(TokenType.SEMICOLON):
            expressao = self.parse_expression()
        self.consume(TokenType.SEMICOLON, "Esperado ';' após return")
        return ComandoReturn(expressao)

    def parse_expression_statement(self) -> ExpressionStatement:
        expressao = self.parse_expression()
        self.consume(TokenType.SEMICOLON, "Esperado ';' após expressão")
        return ExpressionStatement(expressao)

    # ------------------------------------------------------------------
    # Expressões (precedência decrescente)
    # ------------------------------------------------------------------
    def parse_expression(self) -> ASTNode:
        return self.parse_assignment()

    def parse_assignment(self) -> ASTNode:
        esquerda = self.parse_logical_or()
        if self.match(TokenType.ASSIGN):
            operador = self.tokens[self.current - 1]
            valor = self.parse_assignment()
            if isinstance(esquerda, QualifiedIdentifier):
                return AssignmentExpression(esquerda, valor)
            raise SyntaxError("Alvo inválido para atribuição", operador)
        return esquerda

    def parse_logical_or(self) -> ASTNode:
        esquerda = self.parse_logical_and()
        while self.match(TokenType.OR):
            operador = self.tokens[self.current - 1]
            direita = self.parse_logical_and()
            esquerda = BinaryExpression(operador.value, esquerda, direita)
        return esquerda

    def parse_logical_and(self) -> ASTNode:
        esquerda = self.parse_equality()
        while self.match(TokenType.AND):
            operador = self.tokens[self.current - 1]
            direita = self.parse_equality()
            esquerda = BinaryExpression(operador.value, esquerda, direita)
        return esquerda

    def parse_equality(self) -> ASTNode:
        esquerda = self.parse_relational()
        while self.match(TokenType.EQUAL, TokenType.NOT_EQUAL):
            operador = self.tokens[self.current - 1]
            direita = self.parse_relational()
            esquerda = BinaryExpression(operador.value, esquerda, direita)
        return esquerda

    def parse_relational(self) -> ASTNode:
        esquerda = self.parse_shift()
        while self.match(
            TokenType.LESS,
            TokenType.LESS_EQUAL,
            TokenType.GREATER,
            TokenType.GREATER_EQUAL,
        ):
            operador = self.tokens[self.current - 1]
            direita = self.parse_shift()
            esquerda = BinaryExpression(operador.value, esquerda, direita)
        return esquerda

    def parse_shift(self) -> ASTNode:
        esquerda = self.parse_additive()
        while self.match(TokenType.SHIFT_LEFT, TokenType.SHIFT_RIGHT):
            operador = self.tokens[self.current - 1]
            direita = self.parse_additive()
            esquerda = BinaryExpression(operador.value, esquerda, direita)
        return esquerda

    def parse_additive(self) -> ASTNode:
        esquerda = self.parse_multiplicative()
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operador = self.tokens[self.current - 1]
            direita = self.parse_multiplicative()
            esquerda = BinaryExpression(operador.value, esquerda, direita)
        return esquerda

    def parse_multiplicative(self) -> ASTNode:
        esquerda = self.parse_unary()
        while self.match(TokenType.MULTIPLY, TokenType.DIVIDE, TokenType.MODULO):
            operador = self.tokens[self.current - 1]
            direita = self.parse_unary()
            esquerda = BinaryExpression(operador.value, esquerda, direita)
        return esquerda

    def parse_unary(self) -> ASTNode:
        if self.match(TokenType.NOT, TokenType.MINUS, TokenType.PLUS, TokenType.INCREMENT, TokenType.DECREMENT):
            operador = self.tokens[self.current - 1]
            operando = self.parse_unary()
            return UnaryExpression(operador.value, operando)
        return self.parse_primary()

    def parse_primary(self) -> ASTNode:
        if self.match(TokenType.INTEGER_LITERAL):
            token = self.tokens[self.current - 1]
            return Literal(int(token.value), "int")

        if self.match(TokenType.FLOAT_LITERAL):
            token = self.tokens[self.current - 1]
            return Literal(float(token.value), "float")

        if self.match(TokenType.BOOLEAN_LITERAL):
            token = self.tokens[self.current - 1]
            return Literal(token.value == "true", "bool")

        if self.match(TokenType.STRING_LITERAL):
            token = self.tokens[self.current - 1]
            return Literal(self._unescape_string(token.value), "string")

        if self.match(TokenType.CHAR_LITERAL):
            token = self.tokens[self.current - 1]
            return Literal(self._unescape_char(token.value), "char")

        if self.match(TokenType.IDENTIFIER):
            first = self.tokens[self.current - 1]
            return self.parse_qualified_identifier(first)

        if self.match(TokenType.LPAREN):
            expr = self.parse_expression()
            self.consume(TokenType.RPAREN, "Esperado ')' após expressão")
            return expr

        raise SyntaxError("Expressão primária inválida", self.peek())

    def parse_qualified_identifier(self, first_token: Token) -> QualifiedIdentifier:
        partes = [first_token.value]
        while self.match(TokenType.SCOPE_RESOLUTION):
            proximo = self.consume(TokenType.IDENTIFIER, "Esperado identificador após '::'")
            partes.append(proximo.value)
        return QualifiedIdentifier(partes)

    @staticmethod
    def _unescape_string(value: str) -> str:
        try:
            return bytes(value[1:-1], "utf-8").decode("unicode_escape")
        except Exception:
            return value[1:-1]

    @staticmethod
    def _unescape_char(value: str) -> str:
        try:
            return bytes(value[1:-1], "utf-8").decode("unicode_escape")
        except Exception:
            return value[1:-1]


def print_ast(node: Optional[ASTNode], indent: int = 0) -> None:
    spaces = "  " * indent

    if node is None:
        print(f"{spaces}<vazio>")
        return

    if isinstance(node, Programa):
        print(f"{spaces}Programa")
        print_ast(node.funcao_main, indent + 1)
    elif isinstance(node, FuncaoMain):
        print(f"{spaces}FuncaoMain")
        print_ast(node.bloco, indent + 1)
    elif isinstance(node, Bloco):
        print(f"{spaces}Bloco")
        for declaracao in node.declaracoes:
            print_ast(declaracao, indent + 1)
    elif isinstance(node, DeclaracaoVariavel):
        print(f"{spaces}DeclaracaoVariavel {node.tipo} {node.identificador}")
        if node.inicializador:
            print(f"{spaces}  Inicializador:")
            print_ast(node.inicializador, indent + 2)
    elif isinstance(node, ComandoIf):
        print(f"{spaces}ComandoIf")
        print(f"{spaces}  Condicao:")
        print_ast(node.condicao, indent + 2)
        print(f"{spaces}  BlocoThen:")
        print_ast(node.bloco_then, indent + 2)
        if node.bloco_else:
            print(f"{spaces}  BlocoElse:")
            print_ast(node.bloco_else, indent + 2)
    elif isinstance(node, ComandoWhile):
        print(f"{spaces}ComandoWhile")
        print(f"{spaces}  Condicao:")
        print_ast(node.condicao, indent + 2)
        print(f"{spaces}  Bloco:")
        print_ast(node.bloco, indent + 2)
    elif isinstance(node, ForLoop):
        print(f"{spaces}ForLoop")
        print(f"{spaces}  Inicializador:")
        print_ast(node.inicializador, indent + 2)
        print(f"{spaces}  Condicao:")
        print_ast(node.condicao, indent + 2)
        print(f"{spaces}  Incremento:")
        print_ast(node.incremento, indent + 2)
        print(f"{spaces}  Corpo:")
        print_ast(node.bloco, indent + 2)
    elif isinstance(node, ComandoReturn):
        print(f"{spaces}ComandoReturn")
        print_ast(node.expressao, indent + 1)
    elif isinstance(node, ExpressionStatement):
        print(f"{spaces}ExpressionStatement")
        print_ast(node.expressao, indent + 1)
    elif isinstance(node, AssignmentExpression):
        print(f"{spaces}AssignmentExpression")
        print(f"{spaces}  Alvo:")
        print_ast(node.alvo, indent + 2)
        print(f"{spaces}  Valor:")
        print_ast(node.valor, indent + 2)
    elif isinstance(node, BinaryExpression):
        print(f"{spaces}BinaryExpression '{node.operador}'")
        print_ast(node.esquerda, indent + 1)
        print_ast(node.direita, indent + 1)
    elif isinstance(node, UnaryExpression):
        print(f"{spaces}UnaryExpression '{node.operador}'")
        print_ast(node.operando, indent + 1)
    elif isinstance(node, QualifiedIdentifier):
        print(f"{spaces}QualifiedIdentifier: {'::'.join(node.partes)}")
    elif isinstance(node, Literal):
        print(f"{spaces}Literal {node.tipo}: {node.valor!r}")
    else:
        print(f"{spaces}{node.__class__.__name__}")


def main() -> None:
    exemplo_codigo = """
    #include <iostream>

    int main() {
        double media = 12.5;
        int contador = 0;

        for (int i = 0; i < 3; ++i) {
            contador = contador + i;
        }

        if (contador >= 3 && media > 10.0) {
            std::cout << "Ativo";
        } else {
            std::cout << "Inativo";
        }

        while (contador > 0) {
            --contador;
        }

        return 0;
    }
    """

    print("ANALISADOR SINTÁTICO - C++")
    print("=" * 60)

    lexer = Lexer()
    tokens = lexer.tokenize(exemplo_codigo)
    parser = Parser(tokens)
    ast = parser.parse()

    if ast:
        print("\nÁrvore Sintática Abstrata:\n")
        print_ast(ast)
    else:
        print("\nFalha na análise sintática.")


if __name__ == "__main__":
    main()