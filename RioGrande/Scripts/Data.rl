import json

// Adds the empty herald (and boxcar stripe) decals to each car. They show nothing
// until a Rio Grande paint scheme gives them a picture.
func modifyDefinitions(definitions) {
    definitions.merge("rr/xm-1937-aar-40ft", json.load("Data/xm-1937-aar-40ft.json"))
    definitions.merge("rr/xm-sou-class-su-36ft", json.load("Data/xm-sou-class-su-36ft.json"))
    addComponents(definitions, "rr/xm-boxcar01", "Data/xm-boxcar01.json")
    addComponents(definitions, "rr/xm-boxcar02", "Data/xm-boxcar02.json")
    addComponents(definitions, "rr/xm-boxcar03", "Data/xm-boxcar03.json")
    addComponents(definitions, "rr/xm-boxcar04", "Data/xm-boxcar04.json")
    addComponents(definitions, "rr/xm-boxcar05", "Data/xm-boxcar05.json")
    addComponents(definitions, "rr/gb-gondola1", "Data/gb-gondola1.json")
    addComponents(definitions, "rr/gb-gondola02", "Data/gb-gondola02.json")
    addComponents(definitions, "rr/gb-gondola3", "Data/gb-gondola3.json")
    addComponents(definitions, "rr/gb-gondola04", "Data/gb-gondola04.json")
    addComponents(definitions, "rr/gb-gondola05", "Data/gb-gondola05.json")
    addComponents(definitions, "rr/gs-gondola06", "Data/gs-gondola06.json")
    addComponents(definitions, "rr/hm-hopper02", "Data/hm-hopper02.json")
    addComponents(definitions, "rr/hmr-hopper03", "Data/hmr-hopper03.json")
    addComponents(definitions, "rr/ht-hopper01", "Data/ht-hopper01.json")
}

// Older cars keep their components in a list, which a merge would replace, so
// these are appended to it instead.
func addComponents(definitions, identifier, path) {
    var added = json.load(path)
    definitions.modify(identifier, (d) => {
        var list = d["definition"]["components"]
        for c in added {
            list.add(c)
        }
    })
}
