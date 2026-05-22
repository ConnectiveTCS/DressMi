import 'package:flutter/material.dart';

class AppTheme {
  AppTheme._();

  static const Color _primary = Color(0xFF1A1A2E);
  static const Color _secondary = Color(0xFF16213E);
  static const Color _accent = Color(0xFFE94560);

  static final ThemeData light = ThemeData(
    useMaterial3: true,
    colorScheme: ColorScheme.fromSeed(
      seedColor: _accent,
      brightness: Brightness.light,
    ),
    appBarTheme: const AppBarTheme(
      backgroundColor: _primary,
      foregroundColor: Colors.white,
      elevation: 0,
    ),
    navigationRailTheme: const NavigationRailThemeData(
      backgroundColor: _primary,
      selectedIconTheme: IconThemeData(color: _accent),
      unselectedIconTheme: IconThemeData(color: Colors.white54),
      selectedLabelTextStyle: TextStyle(color: _accent),
      unselectedLabelTextStyle: TextStyle(color: Colors.white54),
    ),
    chipTheme: ChipThemeData(
      selectedColor: _accent.withOpacity(0.2),
      checkmarkColor: _accent,
      labelStyle: const TextStyle(fontSize: 13),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
    ),
    fontFamily: 'Roboto',
  );
}
