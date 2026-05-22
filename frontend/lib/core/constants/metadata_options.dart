/// Predefined metadata options (MR7: use enums/choices, NOT free text).
class MetadataOptions {
  MetadataOptions._();

  static const List<String> colours = [
    'black', 'white', 'blue', 'red', 'beige', 'green', 'grey',
    'pink', 'yellow', 'orange', 'purple', 'brown', 'navy', 'multicolour',
  ];

  static const List<String> occasions = [
    'casual', 'work', 'formal', 'party', 'gym', 'travel',
  ];

  static const List<String> seasons = [
    'summer', 'winter', 'spring', 'autumn', 'all-season',
  ];

  static const List<String> categories = [
    'top', 'bottom', 'dress',
  ];

  static String colourLabel(String colour) =>
      colour[0].toUpperCase() + colour.substring(1);

  static String occasionLabel(String occasion) =>
      occasion[0].toUpperCase() + occasion.substring(1);

  static String seasonLabel(String season) =>
      season[0].toUpperCase() + season.substring(1);
}
