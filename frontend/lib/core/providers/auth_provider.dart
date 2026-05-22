import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../api/api_client.dart';

class AuthState {
  const AuthState({this.isLoggedIn = false, this.email});
  final bool isLoggedIn;
  final String? email;

  AuthState copyWith({bool? isLoggedIn, String? email}) {
    return AuthState(
      isLoggedIn: isLoggedIn ?? this.isLoggedIn,
      email: email ?? this.email,
    );
  }
}

class AuthNotifier extends AsyncNotifier<AuthState> {
  @override
  Future<AuthState> build() async {
    final hasToken = await ApiClient.instance.hasValidToken();
    return AuthState(isLoggedIn: hasToken);
  }

  Future<void> login(String email, String password) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final resp = await ApiClient.instance.dio.post(
        '/auth/login/',
        data: {'email': email, 'password': password},
      );
      await ApiClient.instance.saveTokens(
        access: resp.data['access'],
        refresh: resp.data['refresh'],
      );
      return AuthState(isLoggedIn: true, email: email);
    });
  }

  Future<void> logout() async {
    await ApiClient.instance.clearTokens();
    state = const AsyncData(AuthState(isLoggedIn: false));
  }
}

final authStateProvider = AsyncNotifierProvider<AuthNotifier, AuthState>(
  AuthNotifier.new,
);
