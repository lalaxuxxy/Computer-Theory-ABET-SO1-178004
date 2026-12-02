import regex

keywords = {
    "int"  :"INT", 
    "bool" :"BOOL",
    
    "true" :"TRUE",
    "false":"FALSE",
    
    "while":"WHILE",
    
    "if"   :"IF",
    "else" :"ELSE",
    
    "print":"PRINT",
    }

rules = [
    ("VAR"     , r"[a-zA-Z_][a-zA-Z0-9_]*"),
    ("NUM"    , r"[0-9]+"),
    
    ("ASSIGN" , r"="),
    
    ("COMPAR" , r"=="),
    ("COMPAR" , r"<"),
    ("COMPAR" , r">"),
    ("COMPAR" , r"<="),
    ("COMPAR" , r">="),
    ("COMPAR" , r"!="),
    
    ("EQUAT"  , r"\+"),
    ("EQUAT"  , r"\-"),
    ("EQUAT"  , r"\*"),
    ("EQUAT"  , r"/"),
    
    ("LOGIC"  , r"\&\&"),
    ("LOGIC"  , r"\|\|"),
    ("LOGIC"  , r"!"),
    
    ("OP_PAR" , r"\("),
    ("CL_PAR" , r"\)"),
    ("OP_BRAC", r"{"),
    ("CL_BRAC", r"}"),
    
    ("COMMA"  , r"\,"),
    ("DOT"    , r"\."),
    ("SEMICOL", r"\;"),
    ("SPACE"  , r"\s")]

def tokenize(text):
    tokens   = []
    position = 0
    
    while position < len(text):
        for token_type, pattern in rules:
            match = regex.match(pattern, text[position:])
            
            if match:
                value = match.group()
                
                if token_type == "SPACE":
                    position = position + 1
                else:
                    if token_type == "VAR":
                        token_type = keywords.get(value, "VAR")
                    elif token_type == "NUM":
                        token_type = keywords.get(value, "NUM")
                
                    elif token_type == "ASSIGN":
                        token_type = keywords.get(value, "ASSIGN")
                
                    elif token_type == "COMPAR":
                        token_type = keywords.get(value, "COMPAR")
                    
                    elif token_type == "EQUAT":
                        token_type = keywords.get(value, "EQUAT")
                    
                    elif token_type == "LOGIC":
                        token_type = keywords.get(value, "LOGIC")
                    
                    elif token_type == "OP_PAR":
                        token_type = keywords.get(value, "OP_PAR")
                    elif token_type == "CL_PAR":
                        token_type = keywords.get(value, "CL_PAR")
                    elif token_type == "OP_BRAC":
                        token_type = keywords.get(value, "OP_BRAC")
                    elif token_type == "CL_BRAC":
                        token_type = keywords.get(value, "CL_BRAC")
                    
                    elif token_type == "COMMA":
                        token_type = keywords.get(value, "COMMA")
                    elif token_type == "DOT":
                        token_type = keywords.get(value, "DOT")
                    elif token_type == "SEMICOL":
                        token_type = keywords.get(value, "SEMICOL")
                    else:
                        print("error en "+str(position))
                        position = position + 1
                        break
                    tokens.append((token_type, value))
                    position = position + len(value)
                    break
                    
    return(tokens)

def parse(tokens):
    parsed = ""
    actual = []
    actex = []
    numlinea = 0
    for token in tokens:
        actual.append(token)
        actex.append(token[0])
        
        if ((token[0] == "SEMICOL") or (token[0] == "OP_BRAC")):
            accion = actual[0][0]
            unexpected = True
            
            if accion == "VAR":
                expected = [
                ["VAR","ASSIGN","NUM", "SEMICOL"],
                ["VAR","ASSIGN","BOOL","SEMICOL"]]
                for expect in expected:
                    if actex == expect:
                        unexpected = False
                        if actex == expected[0]:
                            parsed = parsed + "{'node': 'Assignment', 'target': '"+str(actual[0][1])+"', 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[2][1])+"}}"
                        elif actex == expected[1]:
                            parsed = parsed + "{'node': 'Assignment', 'target': '"+str(actual[0][1])+"', 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[2][1])+"}}"
                        break

            
            elif accion == "IF":
                expected = [
                ["IF","OP_PAR","NUM", "COMPAR", "NUM", "CL_PAR", "OP_BRAC"],
                ["IF","OP_PAR","VAR", "COMPAR", "NUM", "CL_PAR", "OP_BRAC"],
                ["IF","OP_PAR","NUM", "COMPAR", "VAR", "CL_PAR", "OP_BRAC"],
                ["IF","OP_PAR","VAR", "COMPAR", "VAR", "CL_PAR", "OP_BRAC"],
                ["IF","OP_PAR","FALSE", "CL_PAR", "OP_BRAC"],
                ["IF","OP_PAR","TRUE", "CL_PAR", "OP_BRAC"],
                ["IF","OP_PAR","VAR", "CL_PAR", "OP_BRAC"]]
                
                for expect in expected:
                    if actex == expect:
                        unexpected = False
                        if actex == expected[0]:
                            parsed = parsed + "{'node': 'If', 'conditional': '"+str(actual[3][1])+"', 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[2][1])+"}, 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[4][1])+"}{"
                        elif actex == expected[1]:
                            parsed = parsed + "{'node': 'If', 'conditional': '"+str(actual[3][1])+"', 'value': {'node': 'Varible', 'target': "+str(actual[2][1])+"}, 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[4][1])+"}{"
                        elif actex == expected[2]:
                            parsed = parsed + "{'node': 'If', 'conditional': '"+str(actual[3][1])+"', 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[2][1])+"}, 'value': {'node': 'Varible', 'target': '"+str(actual[4][1])+"'}{"
                        elif actex == expected[3]:
                            parsed = parsed + "{'node': 'If', 'conditional': '"+str(actual[3][1])+"', 'value': {'node': 'Varible', 'target': "+str(actual[2][1])+"}, 'value': {'node': 'Varible', 'target': '"+str(actual[4][1])+"'}{"
                        elif actex == expected[4]:
                            parsed = parsed + "{'node': 'If', 'value': {'node': 'Boolean', 'value': "+str(actual[2][1])+"}{"
                        elif actex == expected[5]:
                            parsed = parsed + "{'node': 'If', 'value': {'node': 'Boolean', 'value': "+str(actual[2][1])+"}{"
                        elif actex == expected[6]:
                            parsed = parsed + "{'node': 'If', 'value': {'node': 'Varible', 'target': '"+str(actual[2][1])+"'}{"
                        break
                    
            
            elif accion == "BOOL":    
                expected = ["BOOL","VAR", "SEMICOL"]
                if actex == expected:
                    unexpected = False
                    parsed = parsed + "{'node': 'Declaration', 'target': '"+str(actual[1][1])+"', 'type': {'Boolean'}}"
            
            elif accion == "INT":    
                expected = ["INT","VAR", "SEMICOL"]
                if actex == expected:
                    unexpected = False
                    parsed = parsed + "{'node': 'Declaration', 'target': '"+str(actual[1][1])+"', 'type': {'Integer'}}"
            
            elif accion == "ELSE":
                expected = ["ELSE", "SEMICOL"]
                if actex == expected:
                    unexpected = False
                    parsed = parsed + "{'node': 'Else'{"
            
            elif accion == "CL_BRAC":
                expected = ["CL_BRAC", "SEMICOL"]
                if actex == expected:
                    unexpected = False
                    parsed = parsed + "}}"
            
            elif accion == "WHILE":
                expected = [
                ["WHILE", "OP_PAR", "NUM",  "COMPAR",  "NUM", "CL_PAR", "OP_BRAC"],
                ["WHILE", "OP_PAR", "VAR",  "COMPAR",  "NUM", "CL_PAR", "OP_BRAC"],
                ["WHILE", "OP_PAR", "NUM",  "COMPAR",  "VAR", "CL_PAR", "OP_BRAC"],
                ["WHILE", "OP_PAR", "VAR",  "COMPAR",  "VAR", "CL_PAR", "OP_BRAC"],
                ["WHILE", "OP_PAR", "FALSE", "CL_PAR", "OP_BRAC"],
                ["WHILE", "OP_PAR", "TRUE", "CL_PAR", "OP_BRAC"],
                ["WHILE", "OP_PAR", "VAR", "CL_PAR", "OP_BRAC"]
                ]
                
                for expect in expected:
                    if actex == expect:
                        unexpected = False
                        if actex == expected[0]:
                            parsed = parsed + "{'node': 'While': {'conditional': '"+str(actual[3][1])+"', 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[2][1])+"}, 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[4][1])+"}"
                        elif actex == expected[1]:
                            parsed = parsed + "{'node': 'While': {'conditional': '"+str(actual[3][1])+"', 'value': {'node': 'Varible', 'target': "+str(actual[2][1])+"}, 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[4][1])+"}"
                        elif actex == expected[2]:
                            parsed = parsed + "{'node': 'While': {'conditional': '"+str(actual[3][1])+"', 'value': {'node': 'IntegerLiteral', 'value': "+str(actual[2][1])+"}, 'value': {'node': 'Varible', 'target': '"+str(actual[4][1])+"'}"
                        elif actex == expected[3]:
                            parsed = parsed + "{'node': 'While': {'conditional': '"+str(actual[3][1])+"', 'value': {'node': 'Varible', 'target': "+str(actual[2][1])+"}, 'value': {'node': 'Varible', 'target': '"+str(actual[4][1])+"'}"
                        elif actex == expected[4]:
                            parsed = parsed + "{'node': 'While': {'value': {'node': 'Boolean', 'value': FALSE}"
                        elif actex == expected[5]:
                            parsed = parsed + "{'node': 'While': {'value': {'node': 'Boolean', 'value': TRUE}"
                        elif actex == expected[6]:
                            parsed = parsed + "{'node': 'While': {'value': {'node': 'Varible', 'target': '"+str(actual[2][1])+"'}"
                        break
                    
                    
            elif accion == "PRINT":
                expected = [
                ["PRINT", "OP_PAR", "NUM", "CL_PAR", "SEMICOL"],
                ["PRINT", "OP_PAR", "VAR", "CL_PAR", "SEMICOL"]
                ]
                
                for expect in expected:
                    if actex == expect:
                        unexpected = False
                        if actex == expected[0]:
                            parsed = parsed + "{'node': 'Print': {'value': {'node': 'IntegerLiteral', 'value': "+str(actual[2][1])+"}}}"
                        elif actex == expected[1]:
                            parsed = parsed + "{'node': 'Print': {'value': {'node': 'Varible', 'target': '"+str(actual[2][1])+"'}}}"
                        break
                    
                    
            numlinea = numlinea + 1
            actual = []
            actex = []
            if unexpected:
                raise SyntaxError("Invalid assignment in line "+str(numlinea) )
            
    return parsed


#tests previos
#"x=13;"
#"x=13; y=12;" #borrar cuando se prepare el ultimo test
testtext = """int x;
int a;
x = 13;
a = 12;
if (true){
    print(a);
    };
"""
testToknz = (tokenize(testtext))
print(testToknz)
print(parse(testToknz))

