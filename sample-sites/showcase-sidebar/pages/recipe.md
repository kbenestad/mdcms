---
title: Recipe
sort: 130
section-id: new
description: The recipe box — servings, ingredients, singular and plural units.
keywords: recipe, ingredients, serves, units, mdcms recipe
---

# Recipe: thin pancakes

The `mdcms recipe` block shows how many people a recipe serves and one line per ingredient. This page also exists in Norwegian and French: pick a language in the selector.

```mdcms recipe
serves: 4
Wheat flour;250;gram;grams
Eggs;3
Milk;0.5;litre;litres
Melted butter;1;tablespoon;tablespoons
Salt;1;pinch;pinches
Butter for frying
```

## The source

````markdown
```mdcms recipe
serves: 4
Wheat flour;250;gram;grams
Eggs;3
Milk;0.5;litre;litres
Melted butter;1;tablespoon;tablespoons
Salt;1;pinch;pinches
Butter for frying
```
````

Each line is `name;quantity;unit singular;unit plural`. Only the name is required.

- The singular unit is used only when the quantity is exactly 1. `0.5 litres` takes the plural.
- One unit (`Flour;250;g`) is used for every quantity.
- The quantity is shown as written: `0,5`, `1/2` and `2-3` all work.

## Translations

The block has no translation lines. Each language is a page variant with its own block: `recipe.nb.md`, `recipe.fr.md`. The text "This serves 4 people" and "Ingredients" comes from `ui-labels:`, so each language can put the number where its grammar wants it.

```yaml
ui-labels:
  recipe-serves:
    en: "This serves {n} people"
    nb: "Dette holder til {n} personer"
    fr: "Pour {n} personnes"
  recipe-ingredients:
    en: Ingredients
    nb: Ingredienser
    fr: Ingrédients
```

## Method

1. Whisk the flour, salt and half the milk to a smooth batter.
2. Whisk in the eggs, then the rest of the milk and the melted butter. Rest 30 minutes.
3. Fry thin pancakes in a little butter over medium heat, about one minute per side.
