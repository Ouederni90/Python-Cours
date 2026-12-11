#Module conversion
""" module de converion de ht a ttc"""


tva = 0.20 #constant
def ht_vers_ttc(prix_ht):
    return round (prix_ht * (1 + tva),2)

if __name__ =="__main__":
    print(ht_vers_ttc(1.5)) 
    print(("Mon nom: " , __name__))