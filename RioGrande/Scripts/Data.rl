import json

// Adds the empty herald (and boxcar stripe) decals to each car. They show nothing
// until a Rio Grande paint scheme gives them a picture.
func modifyDefinitions(definitions) {
    definitions.merge("rr/xm-1937-aar-40ft", json.load("Data/xm-1937-aar-40ft.json"))
    definitions.merge("rr/xm-boxcar01", json.load("Data/xm-boxcar01.json"))
    definitions.merge("rr/xm-boxcar02", json.load("Data/xm-boxcar02.json"))
    definitions.merge("rr/xm-boxcar03", json.load("Data/xm-boxcar03.json"))
    definitions.merge("rr/xm-boxcar04", json.load("Data/xm-boxcar04.json"))
    definitions.merge("rr/xm-boxcar05", json.load("Data/xm-boxcar05.json"))
    definitions.merge("rr/xm-sou-class-su-36ft", json.load("Data/xm-sou-class-su-36ft.json"))
    definitions.merge("rr/gb-gondola1", json.load("Data/gb-gondola1.json"))
    definitions.merge("rr/gb-gondola02", json.load("Data/gb-gondola02.json"))
    definitions.merge("rr/gb-gondola3", json.load("Data/gb-gondola3.json"))
    definitions.merge("rr/gb-gondola04", json.load("Data/gb-gondola04.json"))
    definitions.merge("rr/gb-gondola05", json.load("Data/gb-gondola05.json"))
    definitions.merge("rr/gs-gondola06", json.load("Data/gs-gondola06.json"))
    definitions.merge("rr/hm-hopper02", json.load("Data/hm-hopper02.json"))
    definitions.merge("rr/hmr-hopper03", json.load("Data/hmr-hopper03.json"))
    definitions.merge("rr/ht-hopper01", json.load("Data/ht-hopper01.json"))
    definitions.merge("rr/tm-tankcar01", json.load("Data/tm-tankcar01.json"))
    definitions.merge("rr/tm-tankcar02", json.load("Data/tm-tankcar02.json"))
    definitions.merge("rr/tm-utccicc104", json.load("Data/tm-utccicc104.json"))
    definitions.merge("rr/ne-caboose01", json.load("Data/ne-caboose01.json"))
    definitions.merge("rr/ne-caboose02", json.load("Data/ne-caboose02.json"))
    definitions.merge("rr/ne-caboose03", json.load("Data/ne-caboose03.json"))
    definitions.merge("rr/ne-usra-wood", json.load("Data/ne-usra-wood.json"))
    definitions.merge("rr/ld-f7a", json.load("Data/ld-f7a.json"))
    definitions.merge("rr/ld-f7b", json.load("Data/ld-f7b.json"))
    definitions.merge("rr/ld-gp9", json.load("Data/ld-gp9.json"))
    definitions.merge("rr/ld-sw1", json.load("Data/ld-sw1.json"))
}
