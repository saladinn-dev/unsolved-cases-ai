import requests

cases_wiki = [
    ("the-unsolved-assassination-of-musa-anter", "Musa_Anter", "Diyarbakır"),
    ("the-mystery-of-fereydoun-farrokhzad", "Fereydoun_Farrokhzad", "Bonn"),
    ("the-lead-masks-case", "Lead_masks_case", "Niterói"),
    ("the-chicago-tylenol-murders", "Chicago_Tylenol_murders", "Chicago"),
    ("the-yuba-county-five", "Yuba_County_Five", "Plumas_National_Forest"),
    ("the-villisca-axe-murders", "Villisca_axe_murders", "Villisca,_Iowa"),
    ("the-flannan-isles-lighthouse-mystery", "Flannan_Isles_Lighthouse", "Eilean_Mòr,_Flannan_Isles"),
    ("the-disappearance-of-percy-fawcett", "Percy_Fawcett", "Mato_Grosso"),
    ("the-sodder-children-disappearance", "Sodder_children_disappearance", "Fayetteville,_West_Virginia"),
    ("the-keddie-cabin-murders", "Keddie_murders", "Keddie,_California"),
    ("the-max-headroom-broadcast-intrusion", "Max_Headroom_signal_hijacking", "WTTW"),
    ("the-taos-hum", "The_Hum", "Taos,_New_Mexico"),
    ("the-boy-in-the-box", "Murder_of_Joseph_Augustus_Zarelli", "Fox_Chase,_Philadelphia"),
    ("the-mystery-of-kaspar-hauser", "Kaspar_Hauser", "Nuremberg"),
    ("the-monster-with-21-faces", "Glico_Morinaga_case", "Osaka"),
    ("the-disappearance-of-the-beaumont-children", "Disappearance_of_the_Beaumont_children", "Glenelg,_South_Australia"),
    ("the-ourang-medan-ghost-ship", "Ourang_Medan", "Strait_of_Malacca"),
    ("the-oak-island-money-pit", "Oak_Island_mystery", "Oak_Island"),
    ("dyatlov", "Dyatlov_Pass_incident", "Kholat_Syakhl"),
    ("zodiac", "Zodiac_Killer", "San_Francisco_Bay_Area"),
    ("mh370", "Malaysia_Airlines_Flight_370", "Indian_Ocean"),
    ("dahlia", "Black_Dahlia", "Leimert_Park,_Los_Angeles"),
    ("wow", "Wow!_signal", "Ohio_State_University_Radio_Observatory"),
    ("earhart", "Amelia_Earhart", "Howland_Island"),
    ("ripper", "Jack_the_Ripper", "Whitechapel"),
    ("celeste", "Mary_Celeste", "Azores"),
    ("roanoke", "Roanoke_Colony", "Roanoke_Island"),
    ("bermuda", "Bermuda_Triangle", "Flight_19"),
    ("somerton", "Tamam_Shud_case", "Somerton_Park,_South_Australia"),
    ("tunguska", "Tunguska_event", "Podkamennaya_Tunguska_River"),
    ("hinterkaifeck", "Hinterkaifeck_murders", "Waidhofen,_Bavaria"),
    ("isdal", "Isdal_Woman", "Bergen"),
    ("voynich", "Voynich_manuscript", "Villa_Mondragone"),
]

headers = {
    "User-Agent": "UnsolvedArchivesResearch/1.0 (historical research; contact@unsolvedarchives.org)"
}

print(f"Total mapped cases: {len(cases_wiki)}")
found = 0
for cid, subject_page, scene_page in cases_wiki:
    sub_img = None
    scene_img = None
    
    # 1. Subject / Suspect
    try:
        r1 = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{subject_page}", headers=headers, timeout=5)
        if r1.status_code == 200:
            sub_img = r1.json().get("thumbnail", {}).get("source")
            if not sub_img:
                sub_img = r1.json().get("originalimage", {}).get("source")
    except Exception as e:
        pass
        
    # 2. Scene / Location
    try:
        r2 = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{scene_page}", headers=headers, timeout=5)
        if r2.status_code == 200:
            scene_img = r2.json().get("thumbnail", {}).get("source")
            if not scene_img:
                scene_img = r2.json().get("originalimage", {}).get("source")
    except Exception as e:
        pass
        
    print(f"[{cid}]")
    print(f"   Suspect/Subject: {sub_img}")
    print(f"   Scene/Location : {scene_img}")
