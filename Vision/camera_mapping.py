
import cv2


def main():
    print("ROOT visual feature tracking")
    print("NOTE: this is feature tracking, not SLAM or localization.")

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("ERROR: Could not access ROOT camera.")
        return

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    orb = cv2.ORB_create(nfeatures=1000)

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

    previous_descriptors = None
    previous_keypoints = None

    print("ROOT CAMERA MAPPING - PHASE 1")
    print("-----------------------------")
    print("Press Q to exit.")

    while True:

        success, frame = camera.read()

        if not success:
            print("ERROR: Failed to read camera frame.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        keypoints, descriptors = orb.detectAndCompute(gray, None)

        display = cv2.drawKeypoints(
            frame,
            keypoints,
            None,
            color=(0, 255, 0),
            flags=cv2.DRAW_MATCHES_FLAGS_DRAW_RICH_KEYPOINTS
        )

        if previous_descriptors is not None and descriptors is not None:

            matches = matcher.match(
                previous_descriptors,
                descriptors
            )

            matches = sorted(
                matches,
                key=lambda match: match.distance
            )

            good_matches = matches[:100]

            matched_frame = cv2.drawMatches(
                previous_frame,
                previous_keypoints,
                frame,
                keypoints,
                good_matches,
                None,
                flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS
            )

            cv2.imshow("ROOT Visual Feature Tracking", matched_frame)

            print(
                f"Features: {len(keypoints)} | "
                f"Matches: {len(good_matches)}"
            )

        else:
            cv2.imshow("ROOT Visual Feature Tracking", display)

        previous_frame = frame.copy()
        previous_keypoints = keypoints
        previous_descriptors = descriptors

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
