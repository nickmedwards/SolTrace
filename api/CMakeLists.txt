cmake_minimum_required(VERSION 3.19)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED True)

project(stapi_v2)
# TODO: actaully move this to SolTrace/api
#       make 2 targets one for cpu only and one for cpu+gpu, make arg on STAPIv2
#       also target generation as a function e.g.
# function(soltrace_append_license_path ARG_NAME ARG_VALUE)
#     if(DEFINED ARG_VALUE
#             AND NOT "${ARG_VALUE}" STREQUAL ""
#             AND NOT "${ARG_VALUE}" MATCHES "-NOTFOUND$")
#         list(APPEND SOLTRACE_LICENSE_DEPENDENCY_ARGS
#             "${ARG_NAME}" "${ARG_VALUE}"
#         )
#         set(SOLTRACE_LICENSE_DEPENDENCY_ARGS
#             "${SOLTRACE_LICENSE_DEPENDENCY_ARGS}"
#             PARENT_SCOPE
#         )
#     endif()
# endfunction()

# TODO: something like this to run generation scripts 
# # Example using Python (or replace with bash/sh/etc.)
# find_package(Python3 REQUIRED COMPONENTS Interpreter)

# set(GENERATED_FILE "${CMAKE_CURRENT_BINARY_DIR}/generated.cpp")
# set(SCRIPT_FILE "${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate.py")

# add_custom_command(
#     OUTPUT ${GENERATED_FILE}
#     COMMAND ${Python3_EXECUTABLE} ${SCRIPT_FILE} --output ${GENERATED_FILE}
#     DEPENDS ${SCRIPT_FILE} # Re-runs if the script itself is modified
#     WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
#     COMMENT "Generating ${GENERATED_FILE}..."
#     VERBATIM
# )

# # Attach the generated file to your target so CMake triggers the command
# add_executable(my_app main.cpp ${GENERATED_FILE})

include_directories(
    .
    ../coretrace/simulation_data
    ../coretrace/simulation_results
    ../coretrace/simulation_runner/native_runner
)

include(stapi_v2.cmake)

if(SOLTRACE_BUILD_EMBREE_SUPPORT AND SOLTRACE_BUILD_OPTIX_SUPPORT)
    stapi_v2_make_variant(dll ON ON)
elseif(SOLTRACE_BUILD_EMBREE_SUPPORT)
    stapi_v2_make_variant(dll ON OFF)
elseif(SOLTRACE_BUILD_OPTIX_SUPPORT)
    stapi_v2_make_variant(dll OFF ON)
else()
    stapi_v2_make_variant(dll OFF OFF)
endif()

find_package(Python3 REQUIRED COMPONENTS Interpreter)

set(GLUE_FACTORY_ARGS "${CMAKE_CURRENT_SOURCE_DIR}/glue_factory.py")
if(SOLTRACE_BUILD_OPTIX_SUPPORT)
    list(APPEND GLUE_FACTORY_ARGS -nv)
endif()

# set(STAPI_SRC
# 	stapi_v2.cpp
# 	elements.cpp
# 	io.cpp
# 	optics.cpp
# 	parameters.cpp
# 	results.cpp
# 	runner.cpp
# 	sun.cpp
#     stapi_abi.cpp
#     exception_guard.hpp
#     utils.hpp
#     ../coretrace/simulation_runner/simulation_runner.hpp
# )

# # Add header files for install
# set(STAPI_HEADERS
#     stapi_v2.h
#     stapi_abi.h
# )

# Add header files for IDE visibility
set(STAPI_IDE_HEADERS
    stapi_v2.h
    stapi_abi.h
    exception_guard.hpp
    utils.hpp
    ../coretrace/simulation_runner/simulation_runner.hpp
)

# Group header files for IDEs
source_group("Header Files" FILES ${STAPI_IDE_HEADERS})

# add_library(stapi_v2 SHARED ${STAPI_SRC} ${STAPI_HEADERS})
# set_target_properties(stapi_v2
# 		PROPERTIES
# 		DEBUG_POSTFIX "d"
# 		PREFIX ""
#         POSITION_INDEPENDENT_CODE ON
# 		)

set(GLUE_STAMP "${CMAKE_CURRENT_BINARY_DIR}/glue_factory.stamp")

add_custom_command(
    OUTPUT ${GLUE_STAMP}
    COMMAND
        ${Python3_EXECUTABLE}
        ${GLUE_FACTORY_ARGS}
    DEPENDS
        "${CMAKE_CURRENT_SOURCE_DIR}/stapi_v2.h"
        "${CMAKE_CURRENT_SOURCE_DIR}/glue_factory.py"
    WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
    COMMENT "Running glue_factory.py ..."
    VERBATIM
)

# build options for optional runners
# if(SOLTRACE_BUILD_EMBREE_SUPPORT)
#     target_include_directories(stapi_v2 PRIVATE
#         ../coretrace/simulation_runner/embree_runner
#     )
#     target_compile_definitions(stapi_v2 PRIVATE STAPI_V2_EMBREE_SUPPORT)
#     target_link_libraries(stapi_v2 PRIVATE embree_runner)
#     message(STATUS "[stapi_v2] - Linked Embree")
# endif()

# if(SOLTRACE_BUILD_OPTIX_SUPPORT)
#     target_include_directories(stapi_v2 PRIVATE
#         ../coretrace/simulation_runner/optix_runner
#     )
#     target_compile_definitions(stapi_v2 PRIVATE STAPI_V2_OPTIX_SUPPORT)
#     target_link_libraries(stapi_v2 PRIVATE optix_runner)
#     message(STATUS "[stapi_v2] - Linked Optix")
# endif()

# target_link_libraries(stapi_v2 PRIVATE
#     simdata
#     simresult
#     native_runner
# )

# if(UNIX)
#     target_link_libraries(stapi_v2 PRIVATE pthread)
# endif()

# if (NOT APPLE AND ENABLE_COVERAGE)
#     target_link_options(stapi_v2 PRIVATE --coverage)
#     target_link_libraries(stapi_v2 PRIVATE gcov)
# endif()

# # Link Libraries and Options
# if (MSVC)
#     set(CMAKE_EXE_LINKER_FLAGS "${CMAKE_EXE_LINKER_FLAGS} /SUBSYSTEM:WINDOWS")
#     target_compile_definitions(stapi_v2 PRIVATE STAPI_V2_EXPORTS _STAPI_V2_DLL_)
# endif()

if(NOT SOLTRACE_BUILD_OPTIX_SUPPORT)
    set(PYSOLTRACE_BIN ${CMAKE_CURRENT_SOURCE_DIR}/pysoltrace/pysoltrace/bin/)
    file(MAKE_DIRECTORY ${PYSOLTRACE_BIN})
    add_custom_command(
        TARGET stapi_v2_dll
        POST_BUILD
        COMMAND ${CMAKE_COMMAND}
        ARGS -E copy $<TARGET_FILE:stapi_v2_dll> ${PYSOLTRACE_BIN}
        COMMENT "Copying stapi_v2 to pysoltrace directory"
    )
endif()

if(SOLTRACE_BUILD_OPTIX_SUPPORT)
    set(NVSOLTRACE_BIN ${CMAKE_CURRENT_SOURCE_DIR}/nvsoltrace/nvsoltrace/bin/)
    file(MAKE_DIRECTORY ${NVSOLTRACE_BIN})
    file(MAKE_DIRECTORY ${NVSOLTRACE_BIN}ptx/)
    add_custom_command(
        TARGET stapi_v2_dll
        POST_BUILD
        COMMAND ${CMAKE_COMMAND}
        ARGS -E copy $<TARGET_FILE:stapi_v2_dll> ${NVSOLTRACE_BIN}
        COMMENT "Copying stapi_v2 to nvsoltrace directory"
    )
endif()

install(TARGETS stapi_v2_dll
    EXPORT SolTraceTargets
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
    INCLUDES DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
)

install(FILES ${STAPI_HEADERS}
    DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}/SolTrace/stapi_v2
)
message(STATUS "[stapi_v2] - Installed.")
