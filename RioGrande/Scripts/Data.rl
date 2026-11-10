import json

// Adds the empty herald and stripe decals to each car. They show nothing until a
// Rio Grande paint scheme gives them a picture.
func modifyDefinitions(definitions) {
    definitions.merge("rr/xm-1937-aar-40ft", json.load("Data/xm-1937-aar-40ft.json"))
}
