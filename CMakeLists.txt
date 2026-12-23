cmake_minimum_required(VERSION 4.0)
project(Screensavers LANGUAGES C)
include("${IMPOSSIBLE_SDK_DIR}/cmake/ImpossibleSDK.cmake")
include_directories(engine)
set(ENGINE engine/school.c engine/school_grid.c engine/school_touch.c engine/drift.c engine/sea.c engine/fish.c engine/fish_mesh.c engine/aurora.c engine/fjord.c engine/starfield.c engine/clouds.c engine/clock.c engine/clock_light.c engine/glyphfall.c engine/silk.c engine/engine.c engine/maths.c engine/random.c engine/noise.c engine/frame.c engine/paint.c
    engine/starfield_state.c engine/sea_state.c engine/drift_state.c engine/aurora_state.c)
set_source_files_properties(${ENGINE} PROPERTIES COMPILE_OPTIONS "-mno-mmx;-mno-sse;-mno-sse2;-mno-80387")

set(SAVER_HOST src/arguments.c src/dispatch.c src/leave.c src/saver.c)
set(SAVER_WINDOWS src/fullscreen.c src/preview.c src/settings.c src/stage.c)
impossible_add_program(Screensavers WINDOW TIER 1 SOURCES src/main.c ${SAVER_HOST} ${SAVER_WINDOWS} ${ENGINE})
impossible_add_program(stage-tests CONSOLE TIER 1 SOURCES tests/stage_tests.c ${SAVER_HOST} ${SAVER_WINDOWS} ${ENGINE})
impossible_add_program(engine-tests CONSOLE TIER 0 SOURCES tests/engine_tests.c tests/school_tests.c tests/host_tests.c ${SAVER_HOST} tests/frame_tests.c tests/scene_tests.c tests/silk_tests.c tests/glyphfall_tests.c tests/clock_tests.c tests/starfield_tests.c tests/aurora_tests.c tests/drift_tests.c ${ENGINE})
impossible_add_program(saver-frames CONSOLE TIER 0 SOURCES tools/saver_frames.c ${ENGINE})
