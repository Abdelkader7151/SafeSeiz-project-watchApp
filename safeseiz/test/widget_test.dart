// This is a basic Flutter widget test for the SafeSeiz welcome screen.
//
// To perform an interaction with a widget in your test, use the WidgetTester
// utility in the flutter_test package. For example, you can send tap and scroll
// gestures. You can also use WidgetTester to find child widgets in the widget
// tree, read text, and verify that the values of widget properties are correct.

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import 'package:safeseiz/main.dart';

void main() {
  testWidgets('SafeSeiz opens on the home overview screen', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const SafeSeizApp());

    expect(find.text('Good morning,\nSara'), findsOneWidget);
    expect(find.text('QUICK ACTIONS'), findsOneWidget);
    expect(find.text('Emergency SOS'), findsOneWidget);
    expect(find.text('Daily tip'), findsOneWidget);

    expect(find.byType(Scaffold), findsOneWidget);
  });

  testWidgets('Settings screen opens from home icon', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const SafeSeizApp());

    await tester.tap(find.byIcon(Icons.settings));
    await tester.pumpAndSettle();

    expect(find.text('Settings'), findsOneWidget);
    expect(find.text('NOTIFICATIONS'), findsOneWidget);
    expect(find.text('PREFERENCES'), findsOneWidget);
    expect(find.text('Log out'), findsOneWidget);
    expect(find.text('Help & support'), findsNothing);
    expect(find.text('Privacy policy'), findsNothing);
  });

  testWidgets('Log out navigates to splash screen', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const SafeSeizApp());

    await tester.tap(find.byIcon(Icons.settings));
    await tester.pumpAndSettle();

    await tester.tap(find.text('Log out'));
    await tester.pumpAndSettle();

    expect(find.text('SafeSeiz'), findsOneWidget);
    expect(find.text('Get started'), findsOneWidget);
    expect(find.text('Log in'), findsOneWidget);
  });

  testWidgets('Medical info summary opens from profile edit button', (
    WidgetTester tester,
  ) async {
    await tester.pumpWidget(const SafeSeizApp());

    await tester.tap(find.text('S').first);
    await tester.pumpAndSettle();

    final editButton = find.text('Edit medical information').first;
    await tester.ensureVisible(editButton);
    await tester.tap(editButton);
    await tester.pumpAndSettle();

    expect(find.text('Medical information'), findsOneWidget);
    expect(find.text('DIAGNOSIS'), findsOneWidget);
    expect(find.text('SEIZURE TYPES'), findsOneWidget);
    expect(find.text('MEDICATIONS'), findsOneWidget);
    expect(find.text("DOCTOR'S NOTES"), findsOneWidget);
    expect(find.text('Edit medical information'), findsOneWidget);
  });
}
