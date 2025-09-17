from converter import *
from registers_Table import register_table

labels = []
refs = []
locctrs = []
instructions = []
symbTab = []*2 

final_table = []*5

Converter = Converter()

#reading file
def readFile(file):
    with open(file, "r") as file:
        for line in file:
            parts = line.strip().split()

            if(parts[0] == "RSUB"):
                instruction = parts[0]
                label = ""
                ref = ""
            else:
                label = parts[0] if len(parts) > 2 else ""
                instruction = parts[1] if len(parts) > 2 else parts[0]
                ref = parts[2] if len(parts) > 2 else parts[1]

            labels.append(label)
            instructions.append(instruction)
            refs.append(ref)



def get_locctr():
    locctrs.append("{:04x}".format(startLoc).upper())
    locctrs.append("{:04x}".format(startLoc).upper())
    loc = startLoc
    for i in range(1, len(instructions)-1):
        if instructions[i].startswith('+'):
            loc = loc + 4  
        elif instructions[i] == "BASE":
            locctrs.insert(i, "")
            continue
        elif instructions[i] == "BYTE":
            if refs[i].startswith('X'):
                no = int((len(refs[i]) - 3) / 2)
            elif refs[i].startswith('C'):
                no = len(refs[i]) - 3 
            loc = loc + no
        elif instructions[i] == "RESW":
            no = int(refs[i]) * 3
            loc = loc + no
        elif instructions[i] == "RESB":
            no = int(refs[i])
            loc = loc + no    
        else:    
            for optab in Converter.OPTAB :
                if optab[0] == instructions[i]:
                    loc = loc + int(optab[1])
                    
        hex_no = "{:04x}".format(loc).upper()
        locctrs.append(hex_no)



def get_symbTab():
    for i in range(1, len(locctrs)) :
        if labels[i] != "" : 
            symbTab.append([labels[i], locctrs[i]])


def get_base():
    for i in range(1, len(locctrs)-1):
        if instructions[i] == "BASE":
            for symb in symbTab:
                if symb[0] == refs[i]:
                    return symb[1]


def get_TA(ref, mode):
    direct = 0
    
    if mode == 1 or mode == 2:
        for symb in symbTab:
            if symb[0] == ref or symb[0] == ref[1:] or symb[0] == ref[:-2] :
                return symb[1], direct

        direct = 1  
        return ref[1:].zfill(4), direct
    
    elif mode == 3:
        for symb in symbTab:
            if symb[0] == ref or symb[0] == ref[:-2] :
                return symb[1], direct


def for_ascii(ref):
    r = ref[2:-1]
    # Convert the string to a list of its ASCII byte values
    byte_values = [ord(char) for char in r]
    
    # Format the address and byte values in hexadecimal
    object_code = "".join(f"{byte:02X}" for byte in byte_values)
    
    return object_code


def get_opcode(instruction):
    if instruction.startswith("+"):
        instruction = instruction[1:]
    for optab in Converter.OPTAB :
        if instruction == optab[0] :
            if optab[1] == "2":
                return optab[2]
            decimal = int(optab[2], 16)
            binary = bin(decimal)[2:-2].zfill(6)

            return binary
            

def get_format(instruction):
    if instruction.startswith('+'):
        return 4
    for optab in Converter.OPTAB :
        if instruction == optab[0] :
            return int(optab[1])
        


def get_objcode(locctr, instruction, ref):
    if instruction == "RESB" or instruction == "RESW":
        return ""
    
    format = get_format(instruction)
    base = get_base()
    pc = locctr
    
    opcode = get_opcode(instruction)
    n= 0
    i= 0
    x= 0
    b= 0 
    p= 0 
    e= 0
    nixbpe_list = []

    # n & i
    if instruction == "RSUB":
        n = 1; i = 1
    elif ref.startswith('#'): i = 1; mode = 1
    elif ref.startswith('@'): n = 1; mode = 2
    else: i = 1; n = 1; mode = 3      


    if format == 2:
        regs = ref.split(',')

        if len(regs) < 2:
            for reg, val in register_table.items():

                if reg == regs[0]:
                    r1 = val
            r2 = "0"
        else:    
            for reg, val in register_table.items():
                if reg == regs[0]:
                    r1 = val
                if reg == regs[1]:
                    r2 = val
           
        object_code = opcode + r1 + r2
        return object_code

    #TA
    if instruction == "BYTE":
        if ref[0] == "C":
            object_code = for_ascii(ref)
        elif ref[0] == "X":
            object_code = ref[2:-1]    
        return object_code
    
    elif instruction == "RSUB":
        object_code = int((opcode + hex(n)[2:] + hex(i)[2:]), 2) 
        object_code = hex(object_code)[2:]+ "0000"
        return object_code
    
    else:    
        target_addr, direct = get_TA(ref, mode)

    
    # x
    if ref.endswith(",X"): 
        x = 1

    if format == 1: return opcode
    elif format == 2: #TODO
        return ""
    elif format == 3:
            if direct:
                disp = target_addr[1:]
            else:    
                d = int(target_addr, 16) - int(pc, 16)
                if d > -2048 and d < 2048:
                    if d < 0:
                        disp = hex((1 << 12) + d)[2:].zfill(3)
                    else:    
                        disp = hex(d)[2:].zfill(3)
                    p = 1
                else:
                    disp = int(target_addr, 16) - int(base, 16) 
                    if disp < 0:
                        disp = hex((1 << 12) + disp)[2:].zfill(3)
                    else: 
                        disp = hex(disp)[2:].zfill(3)
                    b = 1
    
    else:
        e = 1 
        if direct:
                disp = hex(int(target_addr))[2:].zfill(5)
                    
        else:
            disp = target_addr.zfill(5)

    nixbpe_list.append(n)
    nixbpe_list.append(i)
    nixbpe_list.append(x)
    nixbpe_list.append(b)
    nixbpe_list.append(p)
    nixbpe_list.append(e)

    nixbpe = ''.join(str(n) for n in nixbpe_list)
    object_code_bin = opcode + nixbpe
    object_code_hex = str(hex(int(object_code_bin, 2))[2:].zfill(3))
    object_code_hex = object_code_hex + disp

    return object_code_hex.upper()


        
            



def HTErec():
    
    with open("HTE.txt", "w") as file:
        start = int(locctrs[0], 16)
        end = int(locctrs[-1], 16)
        length = hex(end - start)[2:].zfill(6)
        name = labels[0].zfill(6)
        first_line = f"H^{name}^{hex(start)[2:].zfill(6)}^{length}"
        T = f"T^"
        file.write(first_line)

        
        
            

def get_final_table():
    for i in range(len(locctrs)):
        if i == 0:
            final_table.append(f"{locctrs[i]} {labels[i]} {instructions[i]} {refs[i]} ")
        elif i == len(locctrs) - 1:
            final_table.append(f"{locctrs[i]} {labels[i]} {instructions[i]} {refs[i]} ")

        else:        
            if locctrs[i+1] != "" :
                if locctrs[i] != "" :
                    obcode = get_objcode(locctrs[i+1], instructions[i], refs[i])
                    
                else:
                    obcode = ""
            else:    
                obcode = get_objcode(locctrs[i+3], instructions[i], refs[i])   
            
            final_table.append(f"{locctrs[i]} {labels[i]} {instructions[i]} {refs[i]} {obcode}")

    # Write to a text file
    with open("output.txt", "w") as file:
        for line in final_table:
            file.write(line + "\n")

    print("Data written to output.txt")
print(":::::::::::::::::::::::::::")




readFile("inSICXE.txt")
startLoc = int(refs[0])
get_locctr()
get_symbTab()
get_final_table()
HTErec()

