import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

/// Responsive shell with NavigationRail (tablet ≥600px) or NavigationBar (mobile).
/// NFR1: tablet-first layout.
class AppShell extends StatelessWidget {
  const AppShell({super.key, required this.child});

  final Widget child;

  static const _destinations = [
    (icon: Icons.checkroom_outlined, label: 'Wardrobe', path: '/wardrobe'),
    (icon: Icons.person_outline, label: 'Body Images', path: '/body-images'),
    (icon: Icons.style_outlined, label: 'Outfit Builder', path: '/outfit-builder'),
    (icon: Icons.auto_awesome_outlined, label: 'Try-On', path: '/tryon'),
    (icon: Icons.bookmark_outline, label: 'Saved', path: '/saved'),
  ];

  int _selectedIndex(BuildContext context) {
    final location = GoRouterState.of(context).matchedLocation;
    final idx = _destinations.indexWhere((d) => location.startsWith(d.path));
    return idx < 0 ? 0 : idx;
  }

  @override
  Widget build(BuildContext context) {
    final isTablet = MediaQuery.of(context).size.width >= 600;
    final selectedIndex = _selectedIndex(context);

    if (isTablet) {
      return Scaffold(
        body: Row(
          children: [
            NavigationRail(
              selectedIndex: selectedIndex,
              onDestinationSelected: (i) =>
                  context.go(_destinations[i].path),
              labelType: NavigationRailLabelType.all,
              destinations: _destinations
                  .map((d) => NavigationRailDestination(
                        icon: Icon(d.icon),
                        label: Text(d.label),
                      ))
                  .toList(),
            ),
            const VerticalDivider(width: 1),
            Expanded(child: child),
          ],
        ),
      );
    }

    return Scaffold(
      body: child,
      bottomNavigationBar: NavigationBar(
        selectedIndex: selectedIndex,
        onDestinationSelected: (i) => context.go(_destinations[i].path),
        destinations: _destinations
            .map((d) => NavigationDestination(
                  icon: Icon(d.icon),
                  label: d.label,
                ))
            .toList(),
      ),
    );
  }
}
