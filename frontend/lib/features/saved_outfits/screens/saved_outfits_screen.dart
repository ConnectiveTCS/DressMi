import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:cached_network_image/cached_network_image.dart';

import '../../../core/api/api_client.dart';
import '../../tryon/screens/tryon_screen.dart';

class SavedOutfitsNotifier extends AsyncNotifier<List<TryonPreview>> {
  @override
  Future<List<TryonPreview>> build() => _fetch();

  Future<List<TryonPreview>> _fetch() async {
    final resp = await ApiClient.instance.dio.get('/tryon/saved/');
    return (resp.data as List).map((e) => TryonPreview.fromJson(e as Map<String, dynamic>)).toList();
  }

  Future<void> refresh() async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(_fetch);
  }
}

final savedOutfitsProvider =
    AsyncNotifierProvider<SavedOutfitsNotifier, List<TryonPreview>>(SavedOutfitsNotifier.new);

class SavedOutfitsScreen extends ConsumerWidget {
  const SavedOutfitsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final savedAsync = ref.watch(savedOutfitsProvider);
    return Scaffold(
      appBar: AppBar(title: const Text('Saved Outfits')),
      body: savedAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('Error: $e')),
        data: (items) => items.isEmpty
            ? const Center(child: Text('No saved outfits yet.\nSave a try-on preview to see it here.', textAlign: TextAlign.center))
            : GridView.builder(
                padding: const EdgeInsets.all(12),
                gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
                  maxCrossAxisExtent: 240,
                  crossAxisSpacing: 8,
                  mainAxisSpacing: 8,
                  childAspectRatio: 0.65,
                ),
                itemCount: items.length,
                itemBuilder: (context, index) => _SavedCard(preview: items[index]),
              ),
      ),
    );
  }
}

class _SavedCard extends StatelessWidget {
  const _SavedCard({required this.preview});
  final TryonPreview preview;

  @override
  Widget build(BuildContext context) {
    return Card(
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Expanded(
            child: preview.previewUrl != null
                ? CachedNetworkImage(imageUrl: preview.previewUrl!, fit: BoxFit.cover)
                : Container(
                    color: Colors.grey.shade200,
                    child: const Icon(Icons.image_outlined, size: 48, color: Colors.grey),
                  ),
          ),
          Padding(
            padding: const EdgeInsets.all(8),
            child: Text(
              preview.aiDisclaimer,
              style: const TextStyle(fontSize: 10, color: Colors.grey),
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
            ),
          ),
        ],
      ),
    );
  }
}
