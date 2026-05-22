import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/api/api_client.dart';

class ClothingItem {
  const ClothingItem({
    required this.id,
    required this.category,
    required this.colour,
    required this.occasions,
    required this.seasons,
    this.imageUrl,
    required this.createdAt,
  });

  final String id;
  final String category;
  final String colour;
  final List<String> occasions;
  final List<String> seasons;
  final String? imageUrl;
  final DateTime createdAt;

  factory ClothingItem.fromJson(Map<String, dynamic> json) => ClothingItem(
        id: json['id'] as String,
        category: json['category'] as String,
        colour: (json['colour'] as String?) ?? '',
        occasions: List<String>.from(json['occasions'] as List? ?? []),
        seasons: List<String>.from(json['seasons'] as List? ?? []),
        imageUrl: json['image_url'] as String?,
        createdAt: DateTime.parse(json['created_at'] as String),
      );
}

class WardrobeNotifier extends AsyncNotifier<List<ClothingItem>> {
  @override
  Future<List<ClothingItem>> build() => _fetchItems();

  Future<List<ClothingItem>> _fetchItems({String? category}) async {
    final resp = await ApiClient.instance.dio.get(
      '/clothing/',
      queryParameters: category != null ? {'category': category} : null,
    );
    return (resp.data as List)
        .map((e) => ClothingItem.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  Future<void> refresh() async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(_fetchItems);
  }

  Future<void> deleteItem(String id) async {
    await ApiClient.instance.dio.delete('/clothing/$id/');
    await refresh();
  }
}

final wardrobeProvider = AsyncNotifierProvider<WardrobeNotifier, List<ClothingItem>>(
  WardrobeNotifier.new,
);
