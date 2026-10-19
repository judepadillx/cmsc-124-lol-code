"""Small helper functions used by the GUI."""


def build_symbol_rows(tokens):
    """
    Return variable declarations detected in a token list.

    Row: (variable_name, initial_value, initial_value_token_type
    Reports the first declaration of a variable only.
    """
    
    rows = []
    seen_variables = set()
    index = 0

    while index < len(tokens):
        token = tokens[index]

        if token.type.name == "I_HAS_A" and index + 1 < len(tokens):
            variable_token = tokens[index + 1]

            if variable_token.type.name == "VARIABLE_IDENTIFIER":
                variable_name = variable_token.lexeme

                if variable_name not in seen_variables:
                    value = "(not initialized)"
                    value_type = ""

                    if index + 3 < len(tokens):
                        itz_token = tokens[index + 2]
                        value_token = tokens[index + 3]

                        if itz_token.type.name == "ITZ":
                            if value_token.type.name.endswith("_LITERAL"):
                                value = value_token.lexeme
                                value_type = value_token.type.name

                    rows.append((variable_name, value, value_type))
                    seen_variables.add(variable_name)

        index += 1

    return rows
