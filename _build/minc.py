"""'MinC' -> 'Ministério da Cultura' (pedido do cliente). Used by the page scripts and by
i18n_build.py, which aliases old translation keys so the English pages keep working."""


def pt(s):
    return (s.replace("Instrução Normativa MinC", "Instrução Normativa do Ministério da Cultura")
             .replace("IN MinC", "IN do Ministério da Cultura")
             .replace("MinC", "Ministério da Cultura"))


def en(s):
    return (s.replace("MinC Normative Instruction", "Ministry of Culture Normative Instruction")
             .replace("MinC", "Ministry of Culture"))
