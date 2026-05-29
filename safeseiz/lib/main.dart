import 'package:flutter/material.dart';
import 'splash.dart';

void main() {
  runApp(const SafeSeizApp());
}

class SafeSeizApp extends StatelessWidget {
  const SafeSeizApp({super.key});

  @override
  Widget build(BuildContext context) {
    final baseTheme = ThemeData(
      colorSchemeSeed: const Color(0xFF3537C7),
      useMaterial3: true,
    );

    return MaterialApp(
      title: 'SafeSeiz',
      theme: baseTheme,
      builder: (context, child) {
        final mediaQuery = MediaQuery.of(context);
        return MediaQuery(
          data: mediaQuery.copyWith(textScaler: const TextScaler.linear(0.88)),
          child: child ?? const SizedBox.shrink(),
        );
      },
      home: const SplashScreen(),
      debugShowCheckedModeBanner: false,
    );
  }
}
