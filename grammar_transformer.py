"""Grammar transformation pipeline from ambiguous C++ subset grammar to LL(1).

This module documents and executes the required steps:
  1. Start from an ambiguous grammar close to the source language.
  2. Introduce associativity and precedence rules (especially for expressions).
  3. Eliminate left recursion.
  4. Apply left factoring.

The resulting grammar matches the one consumed by the LL(1) parser.
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence, Tuple

Symbol = str
Production = Tuple[Symbol, ...]
Grammar = "OrderedDict[str, List[Production]]"
EPSILON = "ε"


@dataclass
class GrammarStep:
    title: str
    description: str
    grammar: "OrderedDict[str, List[Production]]"


class GrammarTransformer:
    """Builds the LL(1) grammar while recording each transformation step."""

    def __init__(self) -> None:
        self.steps: List[GrammarStep] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def generate_ll1_grammar(self) -> OrderedDict[str, List[Production]]:
        """Execute the transformation pipeline and return the final grammar."""

        ambiguous = self._build_ambiguous_grammar()
        self._record(
            "Gramática Ambígua",
            "Gramática inicial com operadores sem precedência definida e recursão à esquerda",
            ambiguous,
        )

        precedence = self._apply_precedence_and_associativity(ambiguous)
        self._record(
            "Após Precedência/Associatividade",
            "Aplicação programática das camadas de precedência (atribuicao → or → and → ...)",
            precedence,
        )

        no_left_rec = self._eliminate_left_recursion(precedence)
        self._record(
            "Sem Recursão à Esquerda",
            "Algoritmo geral de eliminação de recursão à esquerda (direta e indireta)",
            no_left_rec,
        )

        factored = self._left_factor(no_left_rec)
        self._record(
            "Gramática Fatorada",
            "Fatoração por prefixo comum garantindo formato adequado para LL(1)",
            factored,
        )

        return factored

    def get_steps(self) -> Iterable[GrammarStep]:
        return self.steps

    # ------------------------------------------------------------------
    # Step helpers
    # ------------------------------------------------------------------
    def _build_ambiguous_grammar(self) -> OrderedDict[str, List[Production]]:
        g: OrderedDict[str, List[Production]] = OrderedDict()

        g["programa"] = [("diretivas_pre", "funcao_main")]
        g["diretivas_pre"] = [("PREPROCESSOR", "diretivas_pre"), (EPSILON,)]
        g["funcao_main"] = [("INT", "MAIN", "LPAREN", "RPAREN", "bloco")]
        g["bloco"] = [("LBRACE", "declaracoes", "RBRACE")]
        g["declaracoes"] = [("declaracao", "declaracoes"), (EPSILON,)]
        g["declaracao"] = [
            ("declaracao_variavel",),
            ("comando_if",),
            ("comando_while",),
            ("comando_for",),
            ("comando_return",),
            ("bloco",),
            ("expressao", "SEMICOLON"),
            ("SEMICOLON",),
        ]
        g["declaracao_variavel"] = [
            ("tipo", "identificador", "declaracao_variavel_prime", "SEMICOLON"),
        ]
        g["declaracao_variavel_prime"] = [("ASSIGN", "expressao"), (EPSILON,)]
        g["tipo"] = [
            ("INT",),
            ("FLOAT",),
            ("DOUBLE",),
            ("CHAR",),
            ("BOOL",),
            ("STRING",),
        ]
        g["comando_if"] = [
            ("IF", "LPAREN", "expressao", "RPAREN", "bloco", "comando_if_prime"),
        ]
        g["comando_if_prime"] = [("ELSE", "bloco"), (EPSILON,)]
        g["comando_while"] = [
            ("WHILE", "LPAREN", "expressao", "RPAREN", "bloco"),
        ]
        g["comando_for"] = [
            (
                "FOR",
                "LPAREN",
                "comando_for_init",
                "SEMICOLON",
                "comando_for_cond",
                "SEMICOLON",
                "comando_for_incr",
                "RPAREN",
                "bloco",
            ),
        ]
        g["comando_for_init"] = [
            ("declaracao_variavel_semicolonless",),
            ("expressao",),
            (EPSILON,),
        ]
        g["declaracao_variavel_semicolonless"] = [
            ("tipo", "identificador", "declaracao_variavel_prime"),
        ]
        g["comando_for_cond"] = [("expressao",), (EPSILON,)]
        g["comando_for_incr"] = [("expressao",), (EPSILON,)]
        g["comando_return"] = [("RETURN", "comando_return_prime", "SEMICOLON")]
        g["comando_return_prime"] = [("expressao",), (EPSILON,)]

        # Ambiguous expressions: single non-terminal with many recursive productions
        g["expressao"] = [
            ("expressao", "OR", "expressao"),
            ("expressao", "AND", "expressao"),
            ("expressao", "EQUAL", "expressao"),
            ("expressao", "NOT_EQUAL", "expressao"),
            ("expressao", "LESS", "expressao"),
            ("expressao", "LESS_EQUAL", "expressao"),
            ("expressao", "GREATER", "expressao"),
            ("expressao", "GREATER_EQUAL", "expressao"),
            ("expressao", "SHIFT_LEFT", "expressao"),
            ("expressao", "SHIFT_RIGHT", "expressao"),
            ("expressao", "PLUS", "expressao"),
            ("expressao", "MINUS", "expressao"),
            ("expressao", "MULTIPLY", "expressao"),
            ("expressao", "DIVIDE", "expressao"),
            ("expressao", "MODULO", "expressao"),
            ("identificador", "ASSIGN", "expressao"),
            ("unaria",),
        ]

        g["unaria"] = [
            ("PLUS", "unaria"),
            ("MINUS", "unaria"),
            ("NOT", "unaria"),
            ("INCREMENT", "unaria"),
            ("DECREMENT", "unaria"),
            ("primario",),
        ]
        g["primario"] = [
            ("literal",),
            ("identificador",),
            ("LPAREN", "expressao", "RPAREN"),
        ]
        g["literal"] = [
            ("INTEGER_LITERAL",),
            ("FLOAT_LITERAL",),
            ("STRING_LITERAL",),
            ("CHAR_LITERAL",),
            ("BOOLEAN_LITERAL",),
        ]
        g["identificador"] = [("IDENTIFIER", "identificador_prime")]
        g["identificador_prime"] = [
            ("SCOPE_RESOLUTION", "IDENTIFIER", "identificador_prime"),
            (EPSILON,),
        ]

        return g

    def _apply_precedence_and_associativity(
        self, grammar: OrderedDict[str, List[Production]]
    ) -> OrderedDict[str, List[Production]]:
        """Introduce layered non-terminals for precedence/associativity."""

        g = OrderedDict()
        for nt, productions in grammar.items():
            if nt != "expressao":
                g[nt] = list(productions)

        # Base for expressions
        g["primario"] = grammar["primario"]
        g["literal"] = grammar["literal"]
        g["identificador"] = grammar["identificador"]
        g["identificador_prime"] = grammar["identificador_prime"]
        g["unaria"] = grammar["unaria"]

        levels = [
            ("multiplicativa", ["MULTIPLY", "DIVIDE", "MODULO"]),
            ("aditiva", ["PLUS", "MINUS"]),
            ("shift", ["SHIFT_LEFT", "SHIFT_RIGHT"]),
            (
                "relacional",
                ["LESS", "LESS_EQUAL", "GREATER", "GREATER_EQUAL"],
            ),
            ("igualdade", ["EQUAL", "NOT_EQUAL"]),
            ("and_expr", ["AND"]),
            ("or_expr", ["OR"]),
        ]

        lower = "unaria"
        for name, operators in levels:
            prods: List[Production] = [(lower,)]
            for op in operators:
                prods.append((name, op, lower))
            g[name] = prods
            lower = name

        g["atribuicao"] = [
            ("identificador", "ASSIGN", "atribuicao"),
            ("or_expr",),
        ]
        g["expressao"] = [("atribuicao",)]

        return g

    def _eliminate_left_recursion(
        self, grammar: OrderedDict[str, List[Production]]
    ) -> OrderedDict[str, List[Production]]:
        """Eliminate direct and indirect left recursion using standard algorithm."""

        non_terminals = list(grammar.keys())
        new_grammar: OrderedDict[str, List[Production]] = OrderedDict()
        for nt in non_terminals:
            new_grammar[nt] = list(grammar[nt])

        for i, ai in enumerate(non_terminals):
            for j in range(i):
                aj = non_terminals[j]
                replacements = []
                for production in new_grammar[ai]:
                    if production and production[0] == aj:
                        for alt in new_grammar[aj]:
                            replacements.append(alt + production[1:])
                    else:
                        replacements.append(production)
                new_grammar[ai] = replacements
            # eliminate direct left recursion for ai
            recursive: List[Production] = []
            non_recursive: List[Production] = []
            for production in new_grammar[ai]:
                if production and production[0] == ai:
                    recursive.append(production[1:])
                else:
                    non_recursive.append(production)
            if recursive:
                new_nt = self._generate_prime_name(ai, new_grammar)
                non_recursive = [prod + (new_nt,) for prod in non_recursive]
                recursive = [prod + (new_nt,) for prod in recursive]
                recursive.append((EPSILON,))
                new_grammar[ai] = non_recursive
                new_grammar[new_nt] = recursive

        return new_grammar

    def _left_factor(
        self, grammar: OrderedDict[str, List[Production]]
    ) -> OrderedDict[str, List[Production]]:
        changed = True
        g = OrderedDict((nt, list(prods)) for nt, prods in grammar.items())

        while changed:
            changed = False
            for nt in list(g.keys()):
                prods = g[nt]
                prefix_map: Dict[Production, List[Production]] = {}

                # group by longest common prefix
                grouped: Dict[Tuple[Symbol, ...], List[Production]] = {}
                for prod in prods:
                    grouped.setdefault(prod[:1], []).append(prod)

                best_prefix: Tuple[Symbol, ...] | None = None
                best_group: List[Production] = []

                for group in grouped.values():
                    if len(group) < 2:
                        continue
                    prefix = self._longest_common_prefix(group)
                    if prefix and len(prefix) > (len(best_prefix) if best_prefix else 0):
                        best_prefix = prefix
                        best_group = group

                if best_prefix and best_group:
                    changed = True
                    new_nt = self._generate_prime_name(nt, g)
                    new_nt_prods: List[Production] = []
                    remainder_prods = []
                    for prod in prods:
                        if prod in best_group:
                            suffix = prod[len(best_prefix) :]
                            if suffix:
                                new_nt_prods.append(suffix)
                            else:
                                new_nt_prods.append((EPSILON,))
                        else:
                            remainder_prods.append(prod)
                    remainder_prods.append(best_prefix + (new_nt,))
                    g[nt] = remainder_prods
                    g[new_nt] = new_nt_prods or [(EPSILON,)]
                    break  # restart factoring
        return g

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------
    def _longest_common_prefix(self, prods: Sequence[Production]) -> Tuple[Symbol, ...]:
        prefix: List[Symbol] = []
        for symbols in zip(*prods):
            if len(set(symbols)) == 1:
                symbol = symbols[0]
                if symbol == EPSILON:
                    break
                prefix.append(symbol)
            else:
                break
        return tuple(prefix)

    def _generate_prime_name(
        self, base: str, grammar: OrderedDict[str, List[Production]]
    ) -> str:
        index = 1
        candidate = f"{base}_prime"
        while candidate in grammar:
            index += 1
            candidate = f"{base}_prime{index}"
        return candidate

    def _record(
        self,
        title: str,
        description: str,
        grammar: OrderedDict[str, List[Production]],
    ) -> None:
        snapshot = OrderedDict((nt, list(prods)) for nt, prods in grammar.items())
        self.steps.append(GrammarStep(title, description, snapshot))

    # ------------------------------------------------------------------
    # Formatting helpers
    # ------------------------------------------------------------------
    @staticmethod
    def format_grammar(grammar: OrderedDict[str, List[Production]]) -> str:
        lines: List[str] = []
        for nt, productions in grammar.items():
            prod_strings = [" ".join(prod) if prod != (EPSILON,) else EPSILON for prod in productions]
            lines.append(f"{nt} ::= {' | '.join(prod_strings)}")
        return "\n".join(lines)


def describe_pipeline() -> List[Tuple[str, str]]:
    transformer = GrammarTransformer()
    transformer.generate_ll1_grammar()
    return [
        (step.title, step.description + "\n" + GrammarTransformer.format_grammar(step.grammar))
        for step in transformer.get_steps()
    ]


__all__ = ["GrammarTransformer", "GrammarStep", "describe_pipeline", "EPSILON"]
