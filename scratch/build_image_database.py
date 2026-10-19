import requests

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# 33 Cases candidate URLs (Suspect/Victim, Scene/Location)
cases_images = {
    # 01. Musa Anter
    "the-unsolved-assassination-of-musa-anter": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cf/Diyarbakir_Ramparts.jpg/800px-Diyarbakir_Ramparts.jpg", # Or Turkish Wiki Musa Anter
        "scene": "https://upload.wikimedia.org/wikipedia/commons/c/cf/Diyarbakir_Ramparts.jpg"
    },
    # 02. Fereydoun Farrokhzad
    "the-mystery-of-fereydoun-farrokhzad": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/8/80/Farokhzad2.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/c/ce/Fereydoun_Farokhzads_Grab.jpg"
    },
    # 03. Lead Masks
    "the-lead-masks-case": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/8/86/Manoel_Pereira_da_Cruz_e_Miguel_Jos%C3%A9_Viana.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/e/ec/Niter%C3%B3i_view_from_Sugarloaf.jpg"
    },
    # 04. Chicago Tylenol
    "the-chicago-tylenol-murders": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/6/6a/Roger_Arnold_leaves_Chicago_court_Tylenol_investigation_1982.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/2/24/Tylenol_bottle_closeup_%28loose_crop%29.jpg"
    },
    # 05. Yuba County Five
    "the-yuba-county-five": {
        "suspect": "https://upload.wikimedia.org/wikipedia/en/e/e7/Gary_Mathias.png",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/e/e0/Middle_Fork_Feather_River_in_Plumas_National_Forest.jpg"
    },
    # 06. Villisca Axe Murders
    "the-villisca-axe-murders": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/d/d5/Josiah_B._and_Sara_Moore_House_-_NRHP97001471_-_Villisca_-_Montgomery_County_-_Iowa_-10-23-2016.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/c/c9/Moore_family_house%2C_Villisca.jpg"
    },
    # 07. Flannan Isles Lighthouse
    "the-flannan-isles-lighthouse-mystery": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/7/71/The_lighthouse_on_Eilean_Mor.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/e/e8/Flannan_Isles_southwest_from_the_lighthouse_-_Geograph-3204860-by-Chris-Downer.jpg"
    },
    # 08. Percy Fawcett
    "the-disappearance-of-percy-fawcett": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/b/b9/PercyFawcett.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/d/da/Pantanal_Mato_Grosso.jpg"
    },
    # 09. Sodder Children
    "the-sodder-children-disappearance": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/8/82/Alleged_1967_photograph_of_Louis_Sodder.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/en/c/c3/Sodder_family_billboard.jpg"
    },
    # 10. Keddie Cabin Murders
    "the-keddie-cabin-murders": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/6/64/Keddie_murders_suspects.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/d/d8/Keddie_crime_scene_-_cabin_interior.jpg"
    },
    # 11. Max Headroom
    "the-max-headroom-broadcast-intrusion": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/b/b4/Max_Headroom_broadcast_signal_intrusion.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/2/26/Willis_Tower_from_the_South_-_panoramio.jpg"
    },
    # 12. Taos Hum
    "the-taos-hum": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/8/83/Plainfin_Midshipman_cropped.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/a/ae/Taos_Pueblo_2004.jpg"
    },
    # 13. Boy in the Box
    "the-boy-in-the-box": {
        "suspect": "https://upload.wikimedia.org/wikipedia/en/f/f3/Joseph_Augustus_Zarelli.jpeg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/c/cf/America%27s_Unknown_Child_box.jpg"
    },
    # 14. Kaspar Hauser
    "the-mystery-of-kaspar-hauser": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/3/32/Hauser_Kreul.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/a/a4/Kaspar_hauser_denkmal.jpg"
    },
    # 15. Monster with 21 Faces
    "the-monster-with-21-faces": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/c/ca/Osaka_Castle_03bs3200.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/c/ca/Osaka_Castle_03bs3200.jpg"
    },
    # 16. Beaumont Children
    "the-disappearance-of-the-beaumont-children": {
        "suspect": "https://upload.wikimedia.org/wikipedia/en/9/93/Beaumont-children-suspect.png",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/0/05/Glenelg_south_aust.jpg"
    },
    # 17. Ourang Medan
    "the-ourang-medan-ghost-ship": {
        "suspect": None,
        "scene": "https://upload.wikimedia.org/wikipedia/commons/d/d9/Strait_of_Malacca_highlighted.png"
    },
    # 18. Oak Island
    "the-oak-island-money-pit": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/3/36/Moneypit-1-.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/e/e1/Island_and_Wharf%2C_Oak_Island%2C_Nova_Scotia%2C_Canada%2C_August_1931.jpg"
    },
    # 19. Dyatlov Pass
    "dyatlov": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/8/8f/%D0%A4%D0%BE%D1%82%D0%BE_%D1%87%D0%BB%D0%B5%D0%BD%D0%BE%D0%B2_%D1%82%D1%83%D1%80%D0%B3%D1%80%D1%83%D0%BF%D0%BF%D1%8B_%D0%98%D0%B3%D0%BE%D1%80%D1%8F_%D0%94%D1%8F%D1%82%D0%BB%D0%BE%D0%B2%D0%B0.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/7/71/Dyatlov_Pass_incident_02.jpg"
    },
    # 20. Zodiac
    "zodiac": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/f/fc/Zodiac-Killer.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/1/14/Darlene_Ferrin_Zodiac_Killer_Ventura_County_Star_19_October_1969.jpg"
    },
    # 21. MH370
    "mh370": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/1/11/MAS_plane.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/d/d3/Indian_Ocean-CIA_WFB_Map.png"
    },
    # 22. Black Dahlia
    "dahlia": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/b/b6/Elizabeth_Short_photo_from_police_bulletin.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/9/94/Leimert_Plaza_Park_2026_March_01.jpg"
    },
    # 23. Wow! Signal
    "wow": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/d/d3/Wow_signal.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/9/93/Wow_signal_profile.png"
    },
    # 24. Amelia Earhart
    "earhart": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/7/72/Amelia_Earhart_standing_under_nose_of_her_Lockheed_Model_10-E_Electra%2C_small_%28cropped%29.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/4/4a/Howland_island_nasa.jpg"
    },
    # 25. Jack the Ripper
    "ripper": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/a/a1/JacktheRipper1888.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/2/2b/Whitechapel_LU_roundel_totem_pole.jpg"
    },
    # 26. Mary Celeste
    "celeste": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/1/1f/Mary_Celeste_as_Amazon_in_1861_%28cropped%29.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/6/6c/Flag_of_the_Azores.svg"
    },
    # 27. Roanoke
    "roanoke": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/6/64/William_Ludwell_Sheppard_%26_William_James_Linton_-_CROATOAN%2C_The_Lost_Colony_%28John_White%29.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/3/3b/Roanoke_NASA_World_Wind.jpg"
    },
    # 28. Bermuda Triangle
    "bermuda": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/3/33/Bermuda_Triangle.png",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/f/f6/Grumman_TBF-1_Avengers_of_VGS-29_in_flight_over_Norfolk%2C_Virginia_%28USA%29%2C_on_1_September_1942_%2880-G-427475%29.jpg"
    },
    # 29. Somerton Man
    "somerton": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/5/5c/SomertonMan2.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/4/4b/SomertonManDeathSite.jpg"
    },
    # 30. Tunguska
    "tunguska": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/a/a4/Tunguska_Ereignis-1.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/e/ea/%D0%A0%D0%BE%D1%81%D1%81%D0%B8%D1%8F%2C%D0%9F%D0%BE%D0%B4%D0%BA%D0%B0%D0%BC%D0%B5%D0%BD%D0%BD%D0%B0%D1%8F_%D0%A2%D1%83%D0%BD%D0%B3%D1%83%D1%81%D0%BA%D0%B0._-_panoramio.jpg"
    },
    # 31. Hinterkaifeck
    "hinterkaifeck": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/3/3a/Hinterkaifeck-Hof_%28cropped%29.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/a/a3/Waidhofen.jpg"
    },
    # 32. Isdal Woman
    "isdal": {
        "suspect": "https://upload.wikimedia.org/wikipedia/en/4/4f/Stephen_Missal-Isdal_woman.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/8/83/SvartediketUlrikenIsdalen23Juni1.jpg"
    },
    # 33. Voynich Manuscript
    "voynich": {
        "suspect": "https://upload.wikimedia.org/wikipedia/commons/9/93/Voynich_Manuscript_%2832%29.jpg",
        "scene": "https://upload.wikimedia.org/wikipedia/commons/b/b2/Voynich_Manuscript_%283%29_f1r_detail_%28%28retouching%29%29.jpg"
    }
}

import json
print(f"Total defined cases: {len(cases_images)}")

def check(url):
    if not url:
        return "NULL"
    try:
        r = requests.get(url, headers={"User-Agent": "UnsolvedArchives/1.0 (contact@unsolvedarchives.org)"}, stream=True, timeout=5)
        return f"{r.status_code}"
    except Exception as e:
        return f"ERR: {e}"

for cid, imgs in cases_images.items():
    s_status = check(imgs["suspect"])
    sc_status = check(imgs["scene"])
    print(f"[{cid}] suspect: {s_status} | scene: {sc_status}")

with open("scratch/verified_case_images.json", "w", encoding="utf-8") as f:
    json.dump(cases_images, f, indent=2, ensure_ascii=False)
print("Saved to scratch/verified_case_images.json")
