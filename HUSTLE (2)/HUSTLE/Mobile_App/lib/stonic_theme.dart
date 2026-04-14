import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

class StonicTheme {
  static const Color background = Color(0xFF010114);
  static const Color cyan = Color(0xFF00E5FF);
  static const Color pink = Color(0xFFFF0055);
  static const Color glass = Color(0x1AFFFFFF);

  static TextStyle heading = GoogleFonts.orbitron(
    color: cyan,
    fontWeight: FontWeight.bold,
    letterSpacing: 2.0,
  );

  static TextStyle body = GoogleFonts.rajdhani(
    color: Colors.white70,
    fontSize: 16,
  );

  static BoxDecoration glassBox = BoxDecoration(
    color: glass,
    borderRadius: BorderRadius.circular(15),
    border: Border.all(color: Colors.white10),
  );
}
