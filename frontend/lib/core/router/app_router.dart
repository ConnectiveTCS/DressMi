import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../features/auth/screens/login_screen.dart';
import '../../features/auth/screens/register_screen.dart';
import '../../features/wardrobe/screens/wardrobe_screen.dart';
import '../../features/body_images/screens/body_images_screen.dart';
import '../../features/outfit_builder/screens/outfit_builder_screen.dart';
import '../../features/tryon/screens/tryon_screen.dart';
import '../../features/saved_outfits/screens/saved_outfits_screen.dart';
import '../shell/app_shell.dart';
import '../providers/auth_provider.dart';

final appRouterProvider = Provider<GoRouter>((ref) {
  final authState = ref.watch(authStateProvider);

  return GoRouter(
    initialLocation: '/wardrobe',
    redirect: (context, state) {
      // While loading, don't redirect
      if (authState is AsyncLoading) return null;
      final isLoggedIn = authState.valueOrNull?.isLoggedIn ?? false;
      final isAuthRoute =
          state.matchedLocation == '/login' || state.matchedLocation == '/register';

      if (!isLoggedIn && !isAuthRoute) return '/login';
      if (isLoggedIn && isAuthRoute) return '/wardrobe';
      return null;
    },
    routes: [
      GoRoute(path: '/login', name: 'login', builder: (_, __) => const LoginScreen()),
      GoRoute(path: '/register', name: 'register', builder: (_, __) => const RegisterScreen()),
      ShellRoute(
        builder: (context, state, child) => AppShell(child: child),
        routes: [
          GoRoute(
            path: '/wardrobe',
            name: 'wardrobe',
            builder: (_, __) => const WardrobeScreen(),
          ),
          GoRoute(
            path: '/body-images',
            name: 'body-images',
            builder: (_, __) => const BodyImagesScreen(),
          ),
          GoRoute(
            path: '/outfit-builder',
            name: 'outfit-builder',
            builder: (_, __) => const OutfitBuilderScreen(),
          ),
          GoRoute(
            path: '/tryon',
            name: 'tryon',
            builder: (_, __) => const TryonScreen(),
          ),
          GoRoute(
            path: '/saved',
            name: 'saved',
            builder: (_, __) => const SavedOutfitsScreen(),
          ),
        ],
      ),
    ],
  );
});
