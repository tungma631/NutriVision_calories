import csv
import io


def meals_to_csv(meals):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Meal Type", "Food Item", "Portion (g)", "Calories (kcal)", "Protein (g)", "Carbs (g)", "Fat (g)", "Source"])
    for meal in meals:
        for item in meal.items:
            writer.writerow([meal.meal_date.isoformat(), meal.meal_type.title(), item.food_name, item.portion_grams, item.estimated_kcal, item.protein_g, item.carbs_g, item.fat_g, item.source_type])
    return "\ufeff" + output.getvalue()
